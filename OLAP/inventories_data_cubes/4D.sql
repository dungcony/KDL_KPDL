/*
Time(Month) + Product + Store + Location(State): Tổng hợp theo Bang thay vì Thành phố
*/
SELECT year, quarter, month,
    product_key, description, store_key,
    phone_number,
    state,
    SUM(import_quantity) AS import_quantity,
    SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_4D_Month_Product_Store_State
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, month, product_key, description, store_key, phone_number, state;

--  Bảng tổng hợp theo Time(Quarter) + Product + Store + Location(City)--
SELECT year, quarter,
    product_key, description,
    store_key, phone_number,
    state, city,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_4D_Quarter_Product_Store_City
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, product_key, description, store_key, phone_number, state, city;


--  Bảng tổng hợp theo Time(Quarter) + Product + Store + Location(State)
SELECT year, quarter, product_key, description, store_key, phone_number, state,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_4D_Quarter_Product_Store_State
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, product_key, description, store_key, phone_number, state;

-- Bảng tổng hợp theo Time(Year) + Product + Store + Location(City)
SELECT year, product_key, description, store_key, phone_number, state, city,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_4D_Year_Product_Store_City
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, product_key, description, store_key, phone_number, state, city;


-- 78. Bảng tổng hợp theo Time(Year) + Product + Store + Location(State)
IF OBJECT_ID('dbo.Inventory_4D_Year_Product_Store_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_4D_Year_Product_Store_State;
SELECT year, product_key, description, store_key, phone_number, state,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_4D_Year_Product_Store_State
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, product_key, description, store_key, phone_number, state;