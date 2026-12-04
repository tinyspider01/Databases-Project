from getpass import getpass
from mysql.connector import connect, Error

class StockError(Exception):
    pass

def stock(store: int, shipment:int, shipment_items: dict):
    # must unload shipment and move items into the store.
    # note the shipment has arrived and when it had arrived.
    # count the number of items, in case of vendor error or damaged items.
    # inventory will need to be updated with new stock  
    if len(shipment_items) == 0:
        print("Cannot stock 0 items")
        return

    try:
        with connect(
            host="127.0.0.1",
            user = input("Enter username: "),
            password = getpass("Enter password: "), #BrianLaw67
            database = "bmart",
        ) as connection:
            with connection.cursor() as cursor:
                # looks at this in the future, may need to change to shipment table
                cursor.execute("SELECT Store_ID, Vendor_Name, Date_Received FROM Shipments WHERE Shipment_ID = %s FOR UPDATE",(shipment,))

                row = cursor.fetchone()

                if row is None:
                    raise StockError(f"Invalid shipment {shipment}!")
                if row[0] != store:
                    raise StockError(f"Shipment {shipment} does not belong to store {store}!")
                if row[2] is not None:
                    raise StockError(f"Shipment {shipment} was already received on {row[2]}!")

                vendor_name = row[1]

                cursor.execute("UPDATE Shipments SET Date_Received = NOW() WHERE Shipment_ID = %s",(shipment,))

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
                        price = price_row[0] if price_row is not None else 0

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
                    print("  None - the shipment matched exactly.")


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


def main():
    stock(1, 1, {"apple": 1, "banana":2})

if __name__ == "__main__":
    main()