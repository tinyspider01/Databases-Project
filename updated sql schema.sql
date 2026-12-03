--can uncomment out if needed, commented rn so we dont need to rerun test data frequently
--DROP TABLE IF EXISTS Stores, Store Hours, Vendors, Items, Customer_Accounts, Employees, Inventory, Vendor_Items, Orders, Items_In_Order, Shipments, Items_In_Shipment, Reorder_Requests;

CREATE TABLE `Stores`(
    `Store_ID` INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    `Contact_Phone` VARCHAR(20) NOT NULL,
    `Street` VARCHAR(32) NOT NULL,
    `City` VARCHAR(32) NOT NULL,
    `State/Province` CHAR(2) NOT NULL,
    `Postal_Code` VARCHAR(8) NOT NULL,
    `Country` CHAR(2) NOT NULL
);

CREATE TABLE `Store Hours`(
    `Store_ID` INT UNSIGNED NOT NULL PRIMARY KEY,
    `Monday_Hours` VARCHAR(64) NOT NULL,
    `Tuesday_Hours` VARCHAR(64) NOT NULL,
    `Wednesday_Hours` VARCHAR(64) NOT NULL,
    `Thursday_Hours` VARCHAR(64) NOT NULL,
    `Friday_Hours` VARCHAR(64) NOT NULL,
    `Saturday_Hours` VARCHAR(64) NOT NULL,
    `Sunday_Hours` VARCHAR(64) NOT NULL,
    `Holiday_Hours` VARCHAR(64) NOT NULL,
    FOREIGN KEY (`Store_ID`) REFERENCES `Stores`(`Store_ID`)
);

CREATE TABLE `Vendors`(
    `Name` VARCHAR(32) NOT NULL PRIMARY KEY,
    `Contact_Phone` VARCHAR(20) NOT NULL,
    `Contact_Email` VARCHAR(255) NOT NULL
);

CREATE TABLE `Items`(
    `UPC` CHAR(12) NOT NULL PRIMARY KEY,
    `Name` VARCHAR(32) NOT NULL,
    `Standard_Price` DECIMAL(15, 2) NOT NULL,
    `Description` TEXT NOT NULL,
    `Category` VARCHAR(16) NOT NULL
);

CREATE TABLE `Customer_Accounts`(
    `Account_ID` INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    `Membership_ID` BIGINT NULL,
    `First_Name` VARCHAR(32) NOT NULL,
    `Last_Name` VARCHAR(32) NOT NULL,
    `Street` VARCHAR(32) NULL,
    `City` VARCHAR(32) NULL,
    `State/Province` CHAR(2) NULL,
    `Postal_Code` VARCHAR(8) NULL,
    `Country` CHAR(2) NULL,
    `Age` TINYINT NOT NULL,
    `Sex` VARCHAR(16) NULL,
    `Email` VARCHAR(32) NULL,
    `Phone_Number` VARCHAR(20) NULL
);

CREATE TABLE `Employees`(
    `Store_ID` INT UNSIGNED NOT NULL,
    `Employee_ID` INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    `First_Name` VARCHAR(32) NOT NULL,
    `Last_Name` VARCHAR(32) NOT NULL,
    `Position` VARCHAR(32) NOT NULL,
    FOREIGN KEY (`Store_ID`) REFERENCES `Stores`(`Store_ID`)
);

CREATE TABLE `Inventory`(
    `Store_ID` INT UNSIGNED NOT NULL,
    `UPC` CHAR(12) NOT NULL,
    `Current_Stock` MEDIUMINT NOT NULL,
    `Item_Location` TINYINT NOT NULL,
    `Store_Price` DECIMAL(15, 2) NOT NULL,
    `Total_Product_Loss` INT NOT NULL,
    `Value_Lost` DECIMAL(15, 2) NOT NULL,
    `Max_Stock` INT NOT NULL,
    PRIMARY KEY (`Store_ID`, `UPC`),
    FOREIGN KEY (`Store_ID`) REFERENCES `Stores`(`Store_ID`),
    FOREIGN KEY (`UPC`) REFERENCES `Items`(`UPC`)
);

CREATE TABLE `Vendor_Items`(
    `Vendor_Name` VARCHAR(32) NOT NULL,
    `UPC` CHAR(12) NOT NULL,
    `Item_Price` DECIMAL(15, 2) NOT NULL,
    PRIMARY KEY (`Vendor_Name`, `UPC`),
    FOREIGN KEY (`Vendor_Name`) REFERENCES `Vendors`(`Name`),
    FOREIGN KEY (`UPC`) REFERENCES `Items`(`UPC`)
);

CREATE TABLE `Orders`(
    `Order_ID` INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    `Store_ID` INT UNSIGNED NOT NULL,
    `Account_ID` INT UNSIGNED NOT NULL,
    `Street` VARCHAR(32) NULL,
    `City` VARCHAR(32) NULL,
    `State/Province` CHAR(2) NULL,
    `Postal_Code` VARCHAR(8) NULL,
    `Country` CHAR(2) NULL,
    `Time_Ordered` DATETIME NOT NULL,
    `Time_Shipped` DATETIME NULL,
    `Employee_ID` INT UNSIGNED NULL,
    FOREIGN KEY (`Store_ID`) REFERENCES `Stores`(`Store_ID`),
    FOREIGN KEY (`Account_ID`) REFERENCES `Customer_Accounts`(`Account_ID`),
    FOREIGN KEY (`Employee_ID`) REFERENCES `Employees`(`Employee_ID`)
);

CREATE TABLE `Items_In_Order`(
    `Order_ID` INT UNSIGNED NOT NULL,
    `UPC` CHAR(12) NOT NULL,
    `Item_Price` DECIMAL(15, 2) NOT NULL,
    `Quantity` MEDIUMINT NOT NULL,
    PRIMARY KEY (`Order_ID`, `UPC`),
    FOREIGN KEY (`Order_ID`) REFERENCES `Orders`(`Order_ID`),
    FOREIGN KEY (`UPC`) REFERENCES `Items`(`UPC`)
);

CREATE TABLE `Shipments`(
    `Shipment_ID` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    `Vendor_Name` VARCHAR(32) NOT NULL,
    `Store_ID` INT UNSIGNED NOT NULL,
    `Date_Shipped` DATETIME NOT NULL,
    `Estimated_Time_Of_Arrival` DATETIME NOT NULL,
    `Date_Received` DATETIME NULL,
    `Total_Cost` DECIMAL(15, 2) NOT NULL,
    FOREIGN KEY (`Vendor_Name`) REFERENCES `Vendors`(`Name`),
    FOREIGN KEY (`Store_ID`) REFERENCES `Stores`(`Store_ID`)
);

CREATE TABLE `Items_In_Shipment`(
    `Shipment_ID` BIGINT UNSIGNED NOT NULL,
    `UPC` CHAR(12) NOT NULL,
    `Quantity` INT NOT NULL,
    PRIMARY KEY (`Shipment_ID`, `UPC`),
    FOREIGN KEY (`Shipment_ID`) REFERENCES `Shipments`(`Shipment_ID`),
    FOREIGN KEY (`UPC`) REFERENCES `Items`(`UPC`)
);

CREATE TABLE `Reorder_Requests`(
    `Request_ID` INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    `Store_ID` INT UNSIGNED NOT NULL,
    `Vendor_Name` VARCHAR(32) NOT NULL,
    `UPC` CHAR(12) NOT NULL,
    `Quantity` BIGINT NOT NULL,
    `Date_Requested` DATETIME NOT NULL,
    `Shipment_ID` BIGINT UNSIGNED NULL, 
    FOREIGN KEY (`Store_ID`) REFERENCES `Stores`(`Store_ID`),
    FOREIGN KEY (`Vendor_Name`, `UPC`) REFERENCES `Vendor_Items`(`Vendor_Name`, `UPC`),
    FOREIGN KEY (`Shipment_ID`) REFERENCES `Shipments`(`Shipment_ID`)
);
