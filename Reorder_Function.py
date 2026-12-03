import mysql.connector
from mysql.connector import errorcode


def reorder(store_id):
    try:
        with mysql.connector.connect(user='ccdo', password='Brianlaw67',
                                     host='cs314.iwu.edu', database='ccdo') as cnx:
            try:
                with cnx.cursor() as cursor:
                    cursor.execute('SELECT 1 FROM Stores WHERE Store_ID = %s', (store_id,))
                    if cursor.fetchone() is None:
                        print('Invalid store ' + str(store_id) + '!')
                        return

                    cursor.execute('''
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
                        HAVING Needed > 0''', (store_id,))
                    needed = cursor.fetchall()

                    for upc, qty in needed:
                        cursor.execute('''
                            SELECT Vendor_Name FROM Vendor_Items
                            WHERE UPC = %s ORDER BY Item_Price LIMIT 1''', (upc,))
                        vendor = cursor.fetchone()
                        if vendor is None:
                            print('Invalid reorder item ' + str(upc) + '!')
                            cnx.rollback()
                            return

                        cursor.execute('''
                            INSERT INTO Reorder_Requests
                                (Store_ID, Vendor_Name, UPC, Quantity, Date_Requested)
                            VALUES (%s, %s, %s, %s, NOW())''',
                            (store_id, vendor[0], upc, qty))

                    cnx.commit()
                    print('Store', store_id, 'placed', len(needed), 'reorder request(s).')

            except mysql.connector.Error as err:
                print('Error while executing', cursor.statement, '--', str(err))
                cnx.rollback()

    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print('Something is wrong with your user name or password')
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            print('Database does not exist')
        else:
            print(err)
