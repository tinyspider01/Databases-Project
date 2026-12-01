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
            password = getpass("Enter password: "), #BrianLaw67
            database = "",
        ) as connection:
            with connection.cursor() as cursor:
                # looks at this in the future, may need to change to shipment table
                pass

    except Error as e:
        connection.rollback()
        print("Invalid shipment item {} !", e)


def main():
    pass

if __name__ == "__main__":
    main()