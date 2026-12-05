""" CS314 online ordering funciton

Author: Doug Kampschroer
"""

import mysql.connector
from mysql.connector import errorcode

def online_order(store: int, customer: int, order_items: dict[str, int]):
    # Try to open the SQL connection...
    try:

        # This is how "modern" Python wants programmers to do "finally: close"
        with mysql.connector.connect(user='ccdo', password='Brianlaw67', host='cs314.iwu.edu', database='ccdo') as cnx:

            # Same, but now with a cursor for your SQL work
            try:
                with cnx.cursor() as cursor:
                    # Get customer information
                    cursor.execute("Select * FROM `Customer_Accounts` WHERE `Account_ID` = %s", (customer,))
                    customer_info = cursor.fetchone()

                    # Check if customer exists
                    if customer_info is None:
                        print(customer " is not a customer")
                        cnx.rollback()
                        return

                    # Create order
                    cursor.execute("INSERT INTO `Orders` (Store_ID, Account_ID, Street, City, `State/Province`, Postal_Code, Country, Time_Ordered) VALUES (%s, %s, %s, %s, %s, %s, %s, now())", (store, customer_info[0], customer_info[4], customer_info[5], customer_info[6], customer_info[7], customer_info[8]))

                    # Get order ID
                    order_id = cursor.lastrowid

                    # Check every requested item
                    checked_items = []
                    insufficient = []

                    # Get item information
                    for upc, quantity in order_items.items():
                        cursor.execute("SELECT Items.UPC, Items.Name, Inventory.Current_Stock, Inventory.Store_Price FROM Items INNER JOIN Inventory ON Items.UPC = Inventory.UPC WHERE Inventory.Store_ID = %s AND Items.UPC = %s", (store, upc))
                    order = cursor.fetchone()

                    if order is None:
                        # Determine whether UPC exists at all
                        cursor.execute("SELECT Name FROM Items WHERE UPC = %s", (upc,))

                        if cursor.fetchone() is None:
                            print("Invalid item:", upc)
                        else:
                            print("Item not stocked at this store:", upc)

                        cnx.rollback()
                        return

                    if order[2] < quantity:
                        insufficient.append(order[1])

                    checked_items.append((order, quantity))

                    # If inventory is insufficient, cancel order
                    if insufficient:
                        print("Order cannot be completed.")
                        print("Insufficient inventory:", insufficient)

                    # TODO: Check other stores in the same state
                    # to see whether they can fulfill the order.

                        cnx.rollback()
                        return
                
                    # Insert items to items in order table
                    for item, quantity in checked_items:
                        cursor.execute("INSERT INTO `Items_In_Order` (Order_ID, UPC, Item_Price, Quantity) VALUES (%s, %s, %s, %s)", (order_id, order[0], order[3], quantity))

                    # Remove items from stock
                    cursor.execute("UPDATE `Inventory` Set `Current_Stock` = `Current_Stock` - %s WHERE Store_ID = %s AND UPC = %s", (quantity, store, order[0]))

                    total_price += item[3] * quantity

                cnx.commit()

                print("Order successfully placed!")
                print("Order ID:", order_id)
                print("Customer:",
                        customer_info[2], customer_info[3])

                for item, quantity in checked_items:
                    print(item[1], "Quantity:", quantity,
                            "Price:", item[3])

                print("Total price:", total_price)

            # This code should handle any issues DURING SQL work.
            except mysql.connector.Error as err:
                print('Error while executing', cursor.statement, '--', str(err))

                # If some part of our SQL queries errored, explicitly rollback all of them
                # to "reset" the database back to its original state. Only needed for SQL
                # queries that alter the database.
                cnx.rollback()

        # Any additional Python work that doesn't require the database, but does need the database data, can be
        # performed here.

    # Connection errors handled here, with explicit handling for different types of errors.
    except mysql.connector.Error as err:

        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print("Something is wrong with your user name or password")
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            print("Database does not exist")
        else:
            print(err)

def main():
    pass

if __name__ == "__main__":
    main()