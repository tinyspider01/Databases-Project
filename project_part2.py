import datetime

# will set up connection later
# db = mysql.connector.connect(host="...", user="...", password="...", database="...")
db = None


def shipment(store, delivery_date, reorders, shipment_items):
    """
    Called by a vendor when a shipment is ready to go to a BMart store.

    store          - int, the Store_ID the shipment is going to. Example: 3
    delivery_date  - string 'YYYY-MM-DD', when it should arrive. Example: '2026-12-05'
    reorders       - list of ints, the Request_IDs this shipment fulfills.
                     Example: [101, 102]
                     (They must be for this store, not already fulfilled, and
                     all from the same vendor. That is how we find the vendor.)
    shipment_items - dictionary of {UPC: quantity} in the shipment.
                     Example: {111111: 40, 222222: 10}
                     (Must match what the reorders asked for.)

    Steps (one transaction):
        1. Check the store, the reorders, and the items.
        2. Insert a row into Shipments.
        3. Insert a row into Items_In_Shipment for each item.
        4. Set Shipment_ID on each reorder (a NULL Shipment_ID means outstanding).
        5. Set Inventory.ETA for each item shipped.
        6. Add the number of reorders fulfilled to Vendors.Fulfillments.
    If anything fails, everything is rolled back and an error is printed.
    If it works, it commits and prints the manifest, the fulfilled reorders,
    and how many reorders the vendor still has outstanding.
    """
    cursor = db.cursor()

    try:
        # --- check the store ---
        cursor.execute("SELECT Store_ID FROM Stores WHERE Store_ID = %s", (store,))
        if cursor.fetchone() is None:
            raise Exception("Invalid store " + str(store) + "!")

        # --- check the reorders ---
        if len(reorders) == 0:
            raise Exception("No reorder requests given!")

        vendor = None
        requested = {}  # UPC -> total quantity requested

        for request_id in reorders:
            cursor.execute(
                "SELECT Store_ID, Vendor_Name, UPC, Quantity, Shipment_ID "
                "FROM Reorder_Requests WHERE Request_ID = %s", (request_id,))
            row = cursor.fetchone()
            if row is None:
                raise Exception("Invalid reorder request " + str(request_id) + "!")

            row_store, row_vendor, row_upc, row_quantity, row_shipment = row

            if row_store != store:
                raise Exception("Reorder request " + str(request_id) + " is not for store " + str(store) + "!")
            if row_shipment is not None:
                raise Exception("Reorder request " + str(request_id) + " was already fulfilled!")

            if vendor is None:
                vendor = row_vendor
            elif vendor != row_vendor:
                raise Exception("Reorder requests are from different vendors!")

            requested[row_upc] = requested.get(row_upc, 0) + row_quantity

        # --- check the items ---
        total_cost = 0
        prices = {}  

        for upc, quantity in shipment_items.items():
            cursor.execute(
                "SELECT Item_Price FROM Vendor_Items WHERE Vendor_Name = %s AND UPC = %s",
                (vendor, upc))
            row = cursor.fetchone()
            if row is None:
                raise Exception("Invalid shipment item " + str(upc) + "!")
            prices[upc] = row[0]
            total_cost = total_cost + quantity * row[0]

        # shipped items and quantities must match the reorders exactly
        if shipment_items != requested:
            raise Exception("Shipment items do not match the reorder requests!")

        # --- insert the shipment ---
        now = datetime.datetime.now()
        cursor.execute(
            "INSERT INTO Shipments (Vendor_Name, Store_ID, Date_Shipped, "
            "Estimated_Time_Of_Arrival, Total_Cost) VALUES (%s, %s, %s, %s, %s)",
            (vendor, store, now, delivery_date, total_cost))
        shipment_id = cursor.lastrowid

        # --- insert the items and update the store's inventory ETA ---
        for upc, quantity in shipment_items.items():
            cursor.execute(
                "INSERT INTO Items_In_Shipment (Shipment_ID, UPC, Quantity) VALUES (%s, %s, %s)",
                (shipment_id, upc, quantity))
            cursor.execute(
                "UPDATE Inventory SET ETA = %s WHERE Store_ID = %s AND UPC = %s",
                (delivery_date, store, upc))

        # --- mark the reorders as fulfilled ---
        for request_id in reorders:
            cursor.execute(
                "UPDATE Reorder_Requests SET Shipment_ID = %s WHERE Request_ID = %s",
                (shipment_id, request_id))

        # --- update the vendor ---
        cursor.execute(
            "UPDATE Vendors SET Fulfillments = Fulfillments + %s WHERE Name = %s",
            (len(reorders), vendor))

        db.commit()

    except Exception as error:
        db.rollback()
        print("Error:", error)
        return None

    # --- outstanding reorders: Shipment_ID is still NULL ---
    cursor.execute(
        "SELECT COUNT(*) FROM Reorder_Requests "
        "WHERE Vendor_Name = %s AND Store_ID = %s AND Shipment_ID IS NULL",
        (vendor, store))
    outstanding_store = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM Reorder_Requests "
        "WHERE Vendor_Name = %s AND Shipment_ID IS NULL", (vendor,))
    outstanding_total = cursor.fetchone()[0]

    # --- print for the vendor ---
    print("SHIPPING MANIFEST - Shipment #" + str(shipment_id))
    print("Vendor:", vendor, " Store:", store)
    print("Shipped:", now, " Arrives:", delivery_date)
    for upc, quantity in shipment_items.items():
        print("  UPC", upc, "- quantity", quantity, "- price", prices[upc])
    print("Total cost:", total_cost)
    print("Fulfilled reorder requests:", reorders)
    print("Outstanding reorders from store", store, ":", outstanding_store)
    print("Outstanding reorders from all stores:", outstanding_total)

    return shipment_id
