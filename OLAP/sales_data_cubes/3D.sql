-- ===============================================
-- 1. TIME + PRODUCT + CUSTOMER
-- ===============================================

-- ==================== YEAR ====================
-- Year + Product + Customer (CustomerType)
SELECT year,
    product_key, description,
    customer_type,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Year_Product_CustomerType
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY 
    year, 
    product_key, description, 
    customer_type;

-- Year + Product + Customer (CustomerKey)
SELECT
    year,
    product_key, description,
    customer_key, customer_type,
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Year_Product_CustomerKey
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY 
    year, 
    product_key, description, 
    customer_key, customer_type;

-- ==================== QUARTER ====================
-- Quarter + Product + Customer (CustomerType)
SELECT year, quarter,
    product_key, description,
    customer_type,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Quarter_Product_CustomerType
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY 
    year, 
    quarter, 
    product_key, description, 
    customer_type;

-- Quarter + Product + Customer (CustomerKey)
SELECT year, quarter,
    product_key, description,
    customer_key, customer_type,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Quarter_Product_CustomerKey
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, product_key, description, customer_key, customer_type;

-- ==================== MONTH ====================
-- Month + Product + Customer (CustomerType)
SELECT year, quarter, month,
    product_key, description,
    customer_type,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Month_Product_CustomerType
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, month, product_key, description, customer_type;

-- Month + Product + Customer (CustomerKey)
SELECT
    year, quarter, month,
    product_key, description,
    customer_key, customer_type,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Month_Product_CustomerKey
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, month, product_key, description, customer_key, customer_type;


-- ===============================================
-- 2. TIME + PRODUCT + LOCATION
-- ===============================================

-- ==================== YEAR ====================
-- Year + Product + Location (State)
SELECT year,
    product_key, description,
    state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Year_Product_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, product_key, description, state;

-- Year + Product + Location (City)
SELECT year,
    product_key, description,
    state, city,
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Year_Product_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, product_key, description, state, city;

-- ==================== QUARTER ====================
-- Quarter + Product + Location (State)
SELECT year, quarter,
    product_key, description,
    state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Quarter_Product_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, product_key, description, state;

-- Quarter + Product + Location (City)
SELECT year, quarter,
    product_key, description,
    state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Quarter_Product_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, product_key, description, state, city;

-- ==================== MONTH ====================
-- Month + Product + Location (State)
SELECT year, quarter, month,
    product_key, description,
    state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Month_Product_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, month, product_key, description, state;

-- Month + Product + Location (City)
SELECT year, quarter, month,
    product_key, description,
    state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Month_Product_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, month, product_key, description, state, city;


-- ===============================================
-- 3. TIME + CUSTOMER + LOCATION
-- ===============================================

-- ==================== YEAR ====================
-- Year + Customer (CustomerType) + Location (State)
SELECT year,
    customer_type,
    state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Year_CustomerType_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, customer_type, state;

-- Year + Customer (CustomerType) + Location (City)
SELECT year,
    customer_type,
    state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Year_CustomerType_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, customer_type, state, city;

-- Year + Customer (CustomerKey) + Location (State)
SELECT year,
    customer_key, customer_type,
    state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Year_CustomerKey_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, customer_key, customer_type, state;

-- Year + Customer (CustomerKey) + Location (City)
SELECT year,
    customer_key, customer_type,
    state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Year_CustomerKey_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, customer_key, customer_type, state, city;

-- ==================== QUARTER ====================
-- Quarter + Customer (CustomerType) + Location (State)
SELECT year, quarter,
    customer_type,
    state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Quarter_CustomerType_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, customer_type, state;

-- Quarter + Customer (CustomerType) + Location (City)
SELECT year, quarter,
    customer_type,
    state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Quarter_CustomerType_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, customer_type, state, city;

-- Quarter + Customer (CustomerKey) + Location (State)
SELECT year, quarter,
    customer_key, customer_type,
    state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Quarter_CustomerKey_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, customer_key, customer_type, state;

-- Quarter + Customer (CustomerKey) + Location (City)
SELECT year, quarter,
    customer_key, customer_type,
    state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Quarter_CustomerKey_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, customer_key, customer_type, state, city;

-- ==================== MONTH ====================
-- Month + Customer (CustomerType) + Location (State)
IF OBJECT_ID('dbo.Sales_3D_Month_CustomerType_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Month_CustomerType_State;
SELECT year, quarter, month, customer_type, state,
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Month_CustomerType_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, month, customer_type, state;

-- Month + Customer (CustomerType) + Location (City)
IF OBJECT_ID('dbo.Sales_3D_Month_CustomerType_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Month_CustomerType_City;
SELECT year, quarter, month, customer_type, state, city,
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Month_CustomerType_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, month, customer_type, state, city;

-- Month + Customer (CustomerKey) + Location (State)
IF OBJECT_ID('dbo.Sales_3D_Month_CustomerKey_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Month_CustomerKey_State;
SELECT year, quarter, month, customer_key, customer_type, state,
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Month_CustomerKey_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, month, customer_key, customer_type, state;

-- Month + Customer (CustomerKey) + Location (City)
IF OBJECT_ID('dbo.Sales_3D_Month_CustomerKey_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Month_CustomerKey_City;
SELECT year, quarter, month, customer_key, customer_type, state, city,
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Month_CustomerKey_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, month, customer_key, customer_type, state, city;


-- ===============================================
-- 4. CUSTOMER + PRODUCT + LOCATION (NO TIME)
-- ===============================================

-- Customer (CustomerType) + Product + Location (State)
SELECT product_key, description,
    customer_type,
    state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Product_CustomerType_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY product_key, description, customer_type, state;

-- Customer (CustomerType) + Product + Location (City)
SELECT product_key, description,
    customer_type,
    state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Product_CustomerType_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY product_key, description, customer_type, state, city;

-- Customer (CustomerKey) + Product + Location (State)
SELECT product_key, description,
    customer_key, customer_type,
    state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Product_CustomerKey_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY product_key, description, customer_key, customer_type, state;

-- Customer (CustomerKey) + Product + Location (City)
SELECT product_key, description,
    customer_key, customer_type,
    state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_3D_Product_CustomerKey_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY product_key, description, customer_key, customer_type, state, city;