x    import mysql.connector
from mysql.connector import errorcode

def reorder(store_id):
    """Place reorder requests to refill one store's inventory.

    Parameters:
        store_id: the store's ID number, positive integer

    For each item in the store's inventory we need the needed amount:
        needed = Max_Stock - Current_Stock
        Max_Stock is found by taking the amount of items that are currently in a shipment/not here yet
        Current_Stock is just Inventory.Current_Stock
        
    If needed > 0, one row is added to Reorder_Requests for that amount,
    placed with the cheapest vendor that sells the item (Vendor_Items).

    Output (printed to the console):
        - each reorder request placed, or a message that nothing was needed.
        - an error message for a bad store ID, an unknown store, an item no
          vendor sells, or any SQL error. In every error case all requests
          from this call are rolled back, so the database is unchanged.
    """
    # reject bad arguments first
    # (bool is excluded because true/false are technically integers in python)
    if type(store_id) is not int or store_id <= 0:
        print('Invalid store ID ' + repr(store_id) + '! Store ID must be a positive integer.')
        return

    try:
        with mysql.connector.connect(user='ccdo', password='Brianlaw67',
                                     host='cs314.iwu.edu', database='ccdo') as cnx:
            try:
                with cnx.cursor() as cursor:
                    cursor.execute('SELECT 1 FROM Stores WHERE Store_ID = %s', (store_id,))
                    if cursor.fetchone() is None:
                        print('Invalid store ' + str(store_id) + '! No store has that ID.')
                        return

                    # How many more of each item the store needs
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

                    if not needed:
                        print('Store ' + str(store_id) + ': inventory is full (counting pending '
                              'orders and shipments). No reorders needed.')
                        return

                    placed = []
                    for upc, qty in needed:
                        # finding the cheapest vendor that sells this item
                        cursor.execute('''
                            SELECT Vendor_Name FROM Vendor_Items
                            WHERE UPC = %s ORDER BY Item_Price LIMIT 1''', (upc,))
                        vendor = cursor.fetchone()
                        if vendor is None:
                            cnx.rollback()
                            print('Invalid reorder item ' + upc + '! No vendor sells it. '
                                  'No reorders were placed for store ' + str(store_id) + '.')
                            return

                        cursor.execute('''
                            INSERT INTO Reorder_Requests
                                (Store_ID, Vendor_Name, UPC, Quantity, Date_Requested)
                            VALUES (%s, %s, %s, %s, NOW())''',
                            (store_id, vendor[0], upc, qty))
                        placed.append((upc, int(qty), vendor[0]))

                    cnx.commit()
                    print('Store ' + str(store_id) + ': placed ' + str(len(placed)) + ' reorder request(s):')
                    for upc, qty, vendor_name in placed:
                        print('    ' + str(qty) + ' x item ' + upc + ' from ' + vendor_name)

            # if errors occur during the SQL work, undo every insert from this call
            except mysql.connector.Error as err:
                print('Error while executing', cursor.statement, '--', str(err))
                cnx.rollback()

    # connection errors
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print('Something is wrong with your user name or password')
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            print('Database does not exist')
        else:
            print(err)


# ---------------------------------------------------------------------------
# Example calls (test code). Load test_data.sql first.
# ---------------------------------------------------------------------------
if __name__ == '__main__':
    print('--- Valid: store 1001 needs Milk (30, cheapest vendor) and Bread '
          '(25, since 10 are already being shipped); Eggs are full ---')
    reorder(1001)

    print('\n--- Valid: same store again. The requests above are now pending, '
          'so nothing more is needed ---')
    reorder(1001)

    print('\n--- Valid: store 1003 is already full ---')
    reorder(1003)

    print('\n--- Invalid: store 1002 stocks an item no vendor sells. '
          'The Milk request is rolled back too ---')
    reorder(1002)

    print('\n--- Invalid: no store with this ID ---')
    reorder(99999)

    print('\n--- Invalid argument values ---')
    reorder(-5)
    reorder(0)
    reorder('1001')
    reorder(None)
    reorder(10.5)
    reorder(True)
