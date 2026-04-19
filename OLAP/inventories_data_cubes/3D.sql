
-- ===============================================
-- TIME + PRODUCT + STORE
-- ===============================================

-- Year + Product + Store
SELECT year, product_key, description, store_key, phone_number,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Year_Product_Store
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, product_key, description, store_key, phone_number;

-- Quarter + Product + Store
SELECT year, quarter, product_key, description, store_key, phone_number,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Quarter_Product_Store
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, product_key, description, store_key, phone_number;

-- Month + Product + Store
SELECT year, quarter, month, product_key, description, store_key, phone_number,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Month_Product_Store
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, month, product_key, description, store_key, phone_number;


-- ===============================================
-- TIME + PRODUCT + LOCATION
-- ===============================================

-- Year + Product + State
SELECT year, product_key, description, state,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Year_Product_State
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, product_key, description, state;

-- Year + Product + City
SELECT year, product_key, description, state, city,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Year_Product_City
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, product_key, description, state, city;

-- Quarter + Product + State
SELECT year, quarter, product_key, description, state,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Quarter_Product_State
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, product_key, description, state;

-- Quarter + Product + City
SELECT year, quarter, product_key, description, state, city,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Quarter_Product_City
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, product_key, description, state, city;

-- Month + Product + State
SELECT year, quarter, month, product_key, description, state,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Month_Product_State
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, month, product_key, description, state;

-- Month + Product + City
SELECT year, quarter, month, product_key, description, state, city,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Month_Product_City
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, month, product_key, description, state, city;


-- ===============================================
-- TIME + STORE + LOCATION
-- ===============================================

-- Year + Store + State
SELECT year, store_key, phone_number, state,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Year_Store_State
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, store_key, phone_number, state;

-- Year + Store + City
SELECT year, store_key, phone_number, state, city,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Year_Store_City
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, store_key, phone_number, state, city;

-- Quarter + Store + State
SELECT year, quarter, store_key, phone_number, state,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Quarter_Store_State
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, store_key, phone_number, state;

-- Quarter + Store + City
SELECT year, quarter, store_key, phone_number, state, city,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Quarter_Store_City
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, store_key, phone_number, state, city;

-- Month + Store + State
SELECT year, quarter, month, store_key, phone_number, state,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Month_Store_State
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, month, store_key, phone_number, state;

-- Month + Store + City
SELECT year, quarter, month, store_key, phone_number, state, city,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Month_Store_City
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, month, store_key, phone_number, state, city;


-- ===============================================
-- PRODUCT + STORE + LOCATION
-- ===============================================

-- Product + Store + State
SELECT product_key, description, store_key, phone_number, state,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Product_Store_State
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY product_key, description, store_key, phone_number, state;

-- Product + Store + City
SELECT product_key, description, store_key, phone_number, state, city,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Product_Store_City
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY product_key, description, store_key, phone_number, state, city;
