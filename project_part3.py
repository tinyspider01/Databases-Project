from getpass import getpass
from mysql.connector import connect, Error

def stock(store: int, shipment:int, shipment_items: dict):
    # must unload shipment and move items into the store.
    # note the shipment has arrived and when it had arrived.
    # count the number of items, in case of vendor error or damaged items.
    # inventory will need to be updated with new stock  
    try:
        with connect(
            host="127.0.0.1",
            user = input("Enter username: "),
            password = getpass("Enter password: ") #BrianLaw67,
        ) as connection:
            with connection.cursor() as cursor:
                # looks at this in the future, may need to change to shipment table

                cursor.execute("UPDATE Items_In_Shipment SET Items_recieved = 'Arrived' WHERE Shipment_ID = %s", (shipment,))

                cursor.execute("SELECT SUM(Quantity) FROM Items_In_Shipment WHERE Shipment_ID = %s", (shipment,))

                expected_count = cursor.fetchall[0]
                received_amount = sum(shipment_items.values())

                # Check with Professor on what the functionality should be when the order isn't fulfilled correctly.
                if expected_count != received_amount:
                    print(f"Order expected {expected_count}, Recieved {received_amount} error has accured")

                update_inv = ("UPDATE Inventory SET Item_Count = Item_count + %s WHERE Store_id = %s AND UPC = (SELECT UPC FROM Items WHERE name = %s)")
                
                # check if I need to add functionality where people can add new items into the inv
                for item, quantity in shipment_items.items():
                    cursor.execute(update_inv, (quantity, store, item))
                    if cursor.rowcount == 0:
                        print(f"No update for {item} at store {store}")

            connection.commit()
            
            print(f"SELECT Items.Name, Items_In_Shipment.Quantity FROM Items JOIN Items_In_Shipment ON Items.UPC = Items_In_Shipment.UPC")
            print(shipment_items.values())

            list_of_discrep = []
            for _, quantity in shipment_items.items():
                pass
            print(list_of_discrep)

    except Error as e:
        connection.rollback()
        print("Invalid shipment item {} !", e)





def main():
    pass

if __name__ == "__main__":
    main()