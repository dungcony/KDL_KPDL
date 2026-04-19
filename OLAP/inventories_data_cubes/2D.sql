
-- ===============================================
-- TIME + PRODUCT
-- ===============================================

-- Year + Product
SELECT year, product_key, description,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Year_Product
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, product_key, description;

-- Quarter + Product
SELECT year, quarter, product_key, description,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Quarter_Product
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, product_key, description;

-- Month + Product
SELECT year, quarter, month, product_key, description,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Month_Product
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, month, product_key, description;


-- ===============================================
-- TIME + STORE
-- ===============================================

-- Year + Store
SELECT year, store_key, phone_number,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Year_Store
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, store_key, phone_number;

-- Quarter + Store
SELECT year, quarter, store_key, phone_number,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Quarter_Store
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, store_key, phone_number;

-- Month + Store
SELECT year, quarter, month, store_key, phone_number,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Month_Store
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, month, store_key, phone_number;



-- ===============================================
-- TIME + LOCATION
-- ===============================================

-- Year + State
SELECT year, state,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Year_State
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, state;

-- Year + City
SELECT year, state, city,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Year_City
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, state, city;

-- Quarter + State
SELECT year, quarter, state,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Quarter_State
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, state;

-- Quarter + City
SELECT year, quarter, state, city,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Quarter_City
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, state, city;

-- Month + State
SELECT year, quarter, month, state,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Month_State
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, month, state;

-- Month + City
SELECT year, quarter, month, state, city,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Month_City
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, month, state, city;


-- ===============================================
-- PRODUCT + STORE
-- ===============================================

SELECT product_key, description, store_key, phone_number,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Product_Store
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY product_key, description, store_key, phone_number;


-- ===============================================
-- PRODUCT + LOCATION
-- ===============================================

-- Product + State
SELECT product_key, description, state,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Product_State
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY product_key, description, state;

-- Product + City
SELECT product_key, description, state, city,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Product_City
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY product_key, description, state, city;


-- ===============================================
-- STORE + LOCATION
-- ===============================================

-- Store + State
SELECT store_key, phone_number, state,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Store_State
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY store_key, phone_number, state;

-- Store + City
SELECT store_key, phone_number, state, city,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Store_City
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY store_key, phone_number, state, city;
