-- Stores
INSERT INTO Stores (Store_ID, Contact_Phone, Street, City, `State/Province`, Postal_Code, Country) VALUES
    (1001, '309-555-0101', '1 Main St', 'Bloomington', 'IL', '61701', 'US'),
    (1002, '309-555-0102', '2 Main St', 'Normal', 'IL', '61761', 'US'),
    (1003, '309-555-0103', '3 Main St', 'Peoria', 'IL', '61602', 'US'),
    (1004, '217-555-0104', '4 Oak Ave', 'Champaign', 'IL', '61820', 'US')
    (1005, '217-555-0105', '5 Seward St', 'Anchorage', 'AK', '99567', 'US')
    (1006, '217-555-0106', '6 Darby St', 'Eagle River', 'AK', '99577', 'US');

INSERT INTO `Store Hours` (Store_ID, Monday_Hours, Tuesday_Hours, Wednesday_Hours, Thursday_Hours,
                           Friday_Hours, Saturday_Hours, Sunday_Hours, Holiday_Hours) VALUES
    (1001, '7am-10pm', '7am-10pm', '7am-10pm', '7am-10pm', '7am-11pm', '8am-11pm', '9am-8pm', '10am-6pm'),
    (1002, '8am-9pm',  '8am-9pm',  '8am-9pm',  '8am-9pm',  '8am-9pm',  '9am-9pm',  '10am-6pm', 'Closed'),
    (1003, '24 hours', '24 hours', '24 hours', '24 hours', '24 hours', '24 hours', '24 hours', '8am-8pm'),
    (1004, '7am-9pm',  '7am-9pm',  '7am-9pm',  '7am-9pm',  '7am-10pm', '8am-10pm', '9am-7pm',  'Closed');

-- Items
INSERT INTO Items (UPC, Name, Standard_Price, Description, Category) VALUES
    ('000000001001', 'Milk', 3.49, 'Gallon of milk', 'Dairy'),
    ('000000001002', 'Bread', 2.99, 'Loaf of bread', 'Bakery'),
    ('000000001003', 'Eggs', 4.29, 'Dozen eggs', 'Dairy'),
    ('000000001004', 'Rare Item', 9.99, 'No vendor sells this', 'Misc'),
    ('000000001005', 'Apples', 5.99, '3 lb bag of apples', 'Produce'),
    ('000000001006', 'Coffee', 8.49, '12 oz ground coffee', 'Beverages'),
    ('000000001007', 'Paper Towels', 6.99, '6-roll pack', 'Household')
    ('000000001008', 'Super Cookies', 6.99, 'Super Delicious', 'Bakery')
    ('000000001009', 'Example Item Name', 7.59, 'Even we arent sure what this is', 'Miscellaneous')
    ('0000000010010', 'Cooper Bears', 99.98, 'Teddy Bears but way better', 'Household')
    ('0000000010011', 'Phreschy Pharmaceuticals', 10.99, 'Stay Healthy!', 'Pharmacy')
    ('0000000010012', 'Chicago Bears Tshirt', 15.99, '10-2', 'Clothing');

-- Vendors
INSERT INTO Vendors (Name, Contact_Phone, Contact_Email) VALUES
    ('Test Farms', '309-555-0201', 'orders@testfarms.com'),
    ('Test Bakery','309-555-0202', 'orders@testbakery.com'),
    ('Test Grocers', '312-555-0203', 'sales@testgrocers.com');

-- Vendor Items
INSERT INTO Vendor_Items (Vendor_Name, UPC, Item_Price) VALUES
    ('Test Farms', '000000001001', 1.50),
    ('Test Bakery', '000000001001', 1.75),
    ('Test Bakery', '000000001002', 2.00),
    ('Test Farms', '000000001003', 3.00),
    ('Test Grocers', '000000001003', 3.25),
    ('Test Grocers', '000000001005', 3.50),
    ('Test Grocers', '000000001006', 5.25),
    ('Test Grocers', '000000001007', 4.00);

-- Inventory
INSERT INTO Inventory (Store_ID, UPC, Current_Stock, Item_Location, Store_Price, Total_Product_Loss, Max_Stock) VALUES
    (1001, '000000001001', 20, 1, 3.49, 2, 50),
    (1001, '000000001002', 5, 2, 2.99, 4, 40),
    (1001, '000000001003', 30, 1, 4.29, 1, 30),
    (1002, '000000001001', 0, 1, 3.49, 0, 10),
    (1002, '000000001004', 0, 3, 9.99, 0,  5),
    (1003, '000000001001', 50, 1, 3.49, 3, 50),
    (1004, '000000001005', 40, 4, 5.49, 6, 40),
    (1004, '000000001006', 20, 5, 8.49, 0, 20),
    (1004, '000000001007', 25, 6, 6.99, 1, 25);

-- Customers
INSERT INTO Customer_Accounts (Account_ID, Membership_ID, First_Name, Last_Name, Street, City,
                               `State/Province`, Postal_Code, Country, Age, Sex, Email, Phone_Number) VALUES
    (1001, 500001, 'Oakley', 'Fisher', '12 Elm St', 'Bloomington', 'IL', '61701', 'US', 34, 'Female', 'alice.n@example.com', '309-555-0301'),
    (1002, NULL, 'Christopher', 'Clark', '45 Pine Rd', 'Normal', 'IL', '61761', 'US', 22, 'Male', 'ben.c@example.com', '309-555-0302'),
    (1003, 500002, 'Caden', 'Darby', '78 Maple Dr',  'Champaign', 'IL', '61820', 'US', 51, NULL, 'chloe.r@example.com', NULL),
    (1004, NULL, 'Dougy', 'Phresch', NULL, NULL, NULL, NULL, NULL, 19, NULL, NULL, '217-555-0304');

-- Employees
INSERT INTO Employees (Store_ID, Employee_ID, First_Name, Last_Name, Position) VALUES
    (1001, 1001, 'Grace', 'Kim', 'Store Manager'),
    (1001, 1002, 'Henry', 'Lopez', 'Cashier'),
    (1002, 1003, 'Isla', 'Brown', 'Store Manager'),
    (1003, 1004, 'Jack', 'Wilson', 'Stock Associate'),
    (1004, 1005, 'Kara', 'Thompson', 'Store Manager'),
    (1004, 1006, 'Leo', 'Martinez', 'Cashier');

-- Orders
-- In-store orders have an Employee_ID and no shipping address.
-- Online orders have a shipping address and no Employee_ID.
INSERT INTO Orders (Order_ID, Store_ID, Account_ID, Street, City, `State/Province`, Postal_Code, Country,
                    Time_Ordered, Time_Shipped, Employee_ID) VALUES
    (1001, 1001, 1001, NULL, NULL, NULL, NULL, NULL, '2026-11-20 10:15:00', NULL, 1002),
    (1002, 1002, 1002, '45 Pine Rd',  'Normal', 'IL', '61761', 'US', '2026-11-21 18:40:00', '2026-11-22 09:00:00', NULL),
    (1003, 1004, 1003, NULL, NULL, NULL, NULL, NULL, '2026-11-25 14:05:00', NULL, 1006),
    (1004, 1001, 1004, '9 Birch Ln',  'Bloomington', 'IL', '61704', 'US', '2026-12-01 08:30:00', NULL, NULL),
    (1005, 1003, 1001, NULL,  NULL, NULL, NULL, NULL, '2026-12-03 19:58:00', NULL, 1004)
    (1006, 1006, 1004, '15 Brian St',  'Sioux City', 'IN', '62304', 'US', '2026-12-04 04:09:00', NULL, NULL),
    (1007, 1005, 1001, NULL,  NULL, NULL, NULL, NULL, '2026-11-15 19:57:00', NULL, 1004)
    (1008, 1001, 1004, '67 PGE Av',  'Kankakee', 'IL', '61814', 'US', '2026-12-01 09:36:00', NULL, NULL),;

INSERT INTO Items_In_Order (Order_ID, UPC, Item_Price, Quantity) VALUES
    (1001, '000000001001', 3.49, 2),
    (1001, '000000001002', 2.99, 1),
    (1002, '000000001003', 4.29, 1),
    (1003, '000000001005', 5.49, 2),
    (1003, '000000001006', 8.49, 1),
    (1003, '000000001007', 6.99, 1),
    (1004, '000000001002', 2.99, 3),
    (1005, '000000001001', 3.49, 1);

-- Shipments
INSERT INTO Shipments (Shipment_ID, Vendor_Name, Store_ID, Date_Shipped, Estimated_Time_Of_Arrival, Date_Received, Total_Cost) VALUES
    (1001, 'Test Bakery', 1001, NOW(), NOW() + INTERVAL 3 DAY, NULL, 20.00),
    (1002, 'Test Farms', 1001, '2026-11-10 08:00:00', '2026-11-12 12:00:00', '2026-11-12 10:30:00', 60.00),
    (1003, 'Test Grocers', 1004, '2026-11-15 09:00:00', '2026-11-18 12:00:00', '2026-11-18 15:45:00', 182.50);

INSERT INTO Items_In_Shipment (Shipment_ID, UPC, Quantity) VALUES
    (1001, '000000001002', 10),
    (1002, '000000001001', 40),
    (1003, '000000001005', 20),
    (1003, '000000001006', 10),
    (1003, '000000001007', 15);

-- Reorder_Requests
INSERT INTO Reorder_Requests (Store_ID, Vendor_Name, UPC, Quantity, Date_Requested, Shipment_ID) VALUES
    (1001, 'Test Farms',   '000000001001', 40, '2026-11-08 07:00:00', 1002),
    (1004, 'Test Grocers', '000000001005', 20, '2026-11-13 07:00:00', 1003),
    (1004, 'Test Grocers', '000000001006', 10, '2026-11-13 07:00:00', 1003),
    (1004, 'Test Grocers', '000000001007', 15, '2026-11-13 07:00:00', 1003);
