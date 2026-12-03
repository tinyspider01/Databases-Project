import mysql.connector
cnx = mysql.connector.connect(user="root", password="password", database="store_db")


def reorder(store_id):
    cur = cnx.cursor()
    try:
        cur.execute("SELECT 1 FROM Stores WHERE Store_ID = %s", (store_id,))
        if cur.fetchone() is None:
            raise ValueError(f"Invalid store {store_id}!")

        cur.execute("""
            SELECT i.UPC,
                   i.Max_Stock - i.Current_Stock
                   - COALESCE((SELECT SUM(r.Quantity)
                               FROM Reorder_Requests r
                               WHERE r.Store_ID = i.Store_ID AND r.UPC = i.UPC
                                 AND r.Shipment_ID IS NULL), 0)
                   - COALESCE((SELECT SUM(s.Quantity)
                               FROM Items_In_Shipment s
                               JOIN Shipments sh ON sh.Shipment_ID = s.Shipment_ID
                               WHERE sh.Store_ID = i.Store_ID AND s.UPC = i.UPC
                                 AND sh.Date_Received IS NULL), 0) AS Needed
            FROM Inventory i
            WHERE i.Store_ID = %s
            HAVING Needed > 0
        """, (store_id,))
        needed = cur.fetchall()

        for upc, qty in needed:
            cur.execute("""
                SELECT Vendor_Name FROM Vendor_Items
                WHERE UPC = %s ORDER BY Item_Price LIMIT 1
            """, (upc,))
            vendor = cur.fetchone()
            if vendor is None:
                raise ValueError(f"Invalid reorder item {upc}!")

            cur.execute("""
                INSERT INTO Reorder_Requests
                    (Store_ID, Vendor_Name, UPC, Quantity, Date_Requested)
                VALUES (%s, %s, %s, %s, NOW())
            """, (store_id, vendor[0], upc, qty))

        cnx.commit()
        print(f"Store {store_id}: placed {len(needed)} reorder request(s).")

    except Exception as e:
        cnx.rollback()
        print(f"Error: {e}")
    finally:
        cur.close()
