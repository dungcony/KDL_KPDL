
-- ===============================================
-- TIME DIMENSION
-- ===============================================

-- Year
SELECT year, SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_1D_Year
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year;

-- Quarter
SELECT year, quarter,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_1D_Quarter
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter;

-- Month
SELECT year, quarter, month,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_1D_Month
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY year, quarter, month;


-- ===============================================
-- PRODUCT DIMENSION
-- ===============================================

SELECT product_key, description,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_1D_Product
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY product_key, description;


-- ===============================================
-- STORE DIMENSION
-- ===============================================

SELECT store_key, phone_number,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_1D_Store
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY store_key, phone_number;


-- ===============================================
-- LOCATION DIMENSION
-- ===============================================

-- State
SELECT state, SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_1D_State
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY state;

-- City
SELECT state, city,
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_1D_City
FROM dbo.Inventory_4D_Month_Product_Store_City
GROUP BY state, city;
