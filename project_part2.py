import datetime
import mysql.connector

# db connection
db = mysql.connector.connect(user='ccdo', password='Brianlaw67',
                                     host='cs314.iwu.edu', database='ccdo')

# define shipment function
def shipment(store, delivery_date, reorders, shipment_items):
 """
Records a vendor's shipment to a BMart store and marks the reorder
requests it covers as fulfilled.

A vendor calls this once they've packed the items a store asked for and
are ready to send them out.

Arguments:
    store          - The Store_ID the shipment is headed to, as an int.
                     Example: 3
    delivery_date  - When the shipment should arrive, as a 'YYYY-MM-DD' string.
                     Example: '2026-12-05'
    reorders       - A list of Request_IDs (ints) this shipment fulfills.
                     Example: [101, 102]
                     Every request must be for this store, must not already
                     be fulfilled, and must come from the same vendor. That's
                     how we figure out which vendor is shipping.
    shipment_items - A dictionary of {UPC: quantity}, where each UPC is a
                     12-character string.
                     Example: {'111111111111': 40, '222222222222': 10}
                     The items and quantities must match what the reorder
                     requests asked for, exactly.

What it does (all in one transaction):
    1. Checks that the store, reorders, and items are valid.
    2. Adds a row to Shipments.
    3. Adds a row to Items_In_Shipment for each item.
    4. Sets Shipment_ID on each reorder. A reorder with a NULL Shipment_ID
       is still outstanding.
    5. Sets the ETA in Inventory for each item being shipped.
    6. Adds the number of reorders fulfilled to the vendor's Fulfillments.

If anything goes wrong, nothing is saved: the transaction is rolled back and
an error message is printed so the vendor can fix their input.

If everything works, the changes are committed and the function prints the
shipping manifest, the fulfilled reorder requests, and how many reorders the
vendor still has outstanding (both from this store and from all stores).
It returns the new Shipment_ID.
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
        requested = {}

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

        # chekc items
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

        # insert the shipment 
        now = datetime.datetime.now()
        cursor.execute(
            "INSERT INTO Shipments (Vendor_Name, Store_ID, Date_Shipped, "
            "Estimated_Time_Of_Arrival, Total_Cost) VALUES (%s, %s, %s, %s, %s)",
            (vendor, store, now, delivery_date, total_cost))
        shipment_id = cursor.lastrowid

        # insert the items and update the store's inventory ETA
        for upc, quantity in shipment_items.items():
            cursor.execute(
                "INSERT INTO Items_In_Shipment (Shipment_ID, UPC, Quantity) VALUES (%s, %s, %s)",
                (shipment_id, upc, quantity))
            cursor.execute(
                "UPDATE Inventory SET ETA = %s WHERE Store_ID = %s AND UPC = %s",
                (delivery_date, store, upc))

        # mark the reorders as fulfilled 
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

    # outstanding reorders: Shipment_ID is still NULL
    cursor.execute(
        "SELECT COUNT(*) FROM Reorder_Requests "
        "WHERE Vendor_Name = %s AND Store_ID = %s AND Shipment_ID IS NULL",
        (vendor, store))
    outstanding_store = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM Reorder_Requests "
        "WHERE Vendor_Name = %s AND Shipment_ID IS NULL", (vendor,))
    outstanding_total = cursor.fetchone()[0]

    # print for the vendor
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
