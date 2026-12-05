from getpass import getpass
from mysql.connector import connect, Error

class StockError(Exception):
    pass

def stock(store: int, shipment:int, shipment_items: dict):
    """
    The stock function, stocks the shiped items into the store
    :param store: the stores id
    :param shipment: the shipment id
    :param shipment_items:  the items and their quantities.
    
    """

    # Checks before connecting to the database if the shipment is already empty.
    # As well as checking if a quantity of an item is less than 0, no negatives.
    if len(shipment_items) == 0:
        print("Cannot stock 0 items")
        return

    for upc, quantity in shipment_items.items():
        if quantity < 0:
            print(f"Invalid quantity for shipment item {upc}!")
            return

    try:
        with connect(
            host="cs314.iwu.edu",
            user = "ccdo",
            password = getpass("Brianlaw67"),
            database = "ccdo",
        ) as connection:
            with connection.cursor() as cursor:
                # Sets that the shipment has arrived in the database to the correct store
                cursor.execute("SELECT Store_ID, Vendor_Name, Date_Received FROM Shipments WHERE Shipment_ID = %s FOR UPDATE",(shipment,))

                row = cursor.fetchone()

                # checks if the shipment exists, at the right store, and if the shipment was already recieved
                if row is None:
                    raise StockError(f"Invalid shipment {shipment}!")
                if row[0] != store:
                    raise StockError(f"Shipment {shipment} does not belong to store {store}!")
                if row[2] is not None:
                    raise StockError(f"Shipment {shipment} was already received on {row[2]}!")

                vendor_name = row[1]

                # Does the update for when it was recieved
                cursor.execute("UPDATE Shipments SET Date_Received = NOW() WHERE Shipment_ID = %s",(shipment,))

                # Checks that the quanitiy of the items are valid.
                for upc, quantity in shipment_items.items():

                    if quantity < 0:
                        raise StockError(f"Invalid quantity for shipment item {upc}!")

                    cursor.execute("SELECT Name FROM Items WHERE UPC = %s", (upc,))
                    if cursor.fetchone() is None:
                        raise StockError(f"Invalid shipment item {upc}!")

                    cursor.execute(
                        "SELECT 1 FROM Inventory WHERE Store_ID = %s AND UPC = %s",
                        (store, upc),
                    )
                    if cursor.fetchone() is None:
                        raise StockError(f"Item {upc} is not in the inventory of store {store}!")

                    cursor.execute(
                        "SELECT 1 FROM Items_In_Shipment WHERE Shipment_ID = %s AND UPC = %s",
                        (shipment, upc),
                    )
                    if cursor.fetchone() is None:
                        cursor.execute(
                            "INSERT INTO Items_In_Shipment (Shipment_ID, UPC, Quantity, Quantity_Received) "
                            "VALUES (%s, %s, 0, %s)",
                            (shipment, upc, quantity),
                        )
                    else:
                        cursor.execute(
                            "UPDATE Items_In_Shipment SET Quantity_Received = %s "
                            "WHERE Shipment_ID = %s AND UPC = %s",
                            (quantity, shipment, upc),
                        )

                    cursor.execute(
                        "UPDATE Inventory SET Current_Stock = Current_Stock + %s "
                        "WHERE Store_ID = %s AND UPC = %s",
                        (quantity, store, upc),
                    )

                cursor.execute(
                    "UPDATE Items_In_Shipment SET Quantity_Received = 0 "
                    "WHERE Shipment_ID = %s AND Quantity_Received IS NULL",
                    (shipment,),
                )

                cursor.execute(
                    "SELECT s.UPC, i.Name, s.Quantity, s.Quantity_Received "
                    "FROM Items_In_Shipment as s JOIN Items as i ON i.UPC = s.UPC "
                    "WHERE s.Shipment_ID = %s",
                    (shipment,),
                )
                all_items = cursor.fetchall()

                # unloads the shipment, and adds the items into inventory.
                for upc, name, expected, received in all_items:
                    if received < expected:
                        shortage = expected - received

                        cursor.execute(
                            "SELECT 1 FROM Inventory WHERE Store_ID = %s AND UPC = %s",
                            (store, upc),
                        )
                        if cursor.fetchone() is None:
                            raise StockError(f"Item {upc} is not in the inventory of store {store}!")

                        cursor.execute(
                            "SELECT Item_Price FROM Vendor_Items WHERE Vendor_Name = %s AND UPC = %s",
                            (vendor_name, upc),
                        )
                        price_row = cursor.fetchone()
                         
                        if price_row is not None: 
                            price = price_row[0]
                        else:
                            0

                        cursor.execute(
                            "UPDATE Inventory "
                            "SET Total_Product_Loss = Total_Product_Loss + %s, "
                            "    Value_Lost = Value_Lost + %s "
                            "WHERE Store_ID = %s AND UPC = %s",
                            (shortage, shortage * price, store, upc),
                        )

                cursor.execute(
                    "UPDATE Vendors SET Fulfillments = Fulfillments + 1 WHERE Name = %s",
                    (vendor_name,),
                )

                connection.commit()

                # Prints the shipment details after the stock function is complete.
                print(f"\nShipment {shipment} from {vendor_name} received at store {store}.")

                print("\nWhat the vendor said was in the shipment:")
                for upc, name, expected, received in all_items:
                    print(f"  {name} (UPC {upc}): {expected}")

                print("\nWhat was actually stocked:")
                for upc, name, expected, received in all_items:
                    print(f"  {name} (UPC {upc}): {received}")

                print("\nDiscrepancies:")
                found_any = False
                for upc, name, expected, received in all_items:
                    if expected != received:
                        found_any = True
                        print(f"  {name} (UPC {upc}): expected {expected}, received {received} "
                            f"(difference {received - expected})")
                if not found_any:
                    print("The shipment did not match exactly.")


    # handles any errors in the system
    except StockError as e:
        if connection is not None:
            connection.rollback()
        print(e)

    except Error as e:
        connection.rollback()
        print(f"Invalid shipment item {e} !")

    finally:
        cursor.close()
        connection.close()