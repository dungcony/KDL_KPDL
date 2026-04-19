-- ===============================================
-- 1. TIME + PRODUCT
-- ===============================================
------------------------------------------------ YEAR ----------------------------------------
SELECT year,
    product_key, description,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Year_Product
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, product_key, description;

------------------------------------------------QUARTER----------------------------------------

SELECT year, quarter,
    product_key, description,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Quarter_Product
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, product_key, description;

------------------------------------------------MONTH----------------------------------------

SELECT year, quarter, month,
    product_key, description,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Month_Product
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, month, product_key, description;

-- ===============================================
-- 2. TIME  + CUSTOMER
-- ===============================================
------------------------------------------------ YEAR ----------------------------------------
SELECT year,
    customer_type,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Year_CustomerType
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, customer_type;

SELECT year,
    customer_key, customer_type,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Year_CustomerKey
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, customer_key, customer_type;
------------------------------------------------ QUARTER ----------------------------------------
SELECT year, quarter,
    customer_type,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Quarter_CustomerType
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, customer_type;

SELECT year, quarter,
    customer_key, customer_type,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Quarter_CustomerKey
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, customer_key, customer_type;
------------------------------------------------ MONTH ----------------------------------------
SELECT year, quarter, month,
    customer_key, customer_type,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Month_CustomerKey
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, month, customer_key, customer_type;

SELECT year, quarter, month,
    customer_type,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Month_CustomerType
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, month, customer_type;

-- ===============================================
-- 3. TIME + Location
-- ===============================================

------------------------------------------------ YEAR ----------------------------------------
SELECT year,
    state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Year_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, state, city;

SELECT year,
    state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Year_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, state;
------------------------------------------------ QUARTER ----------------------------------------
SELECT year, quarter,
    state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Quarter_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, state, city;


SELECT year,
    quarter, state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Quarter_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, state;
------------------------------------------------ MONTH ----------------------------------------

SELECT year, quarter, month,
    state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Month_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, month, state, city;

SELECT year, quarter, month,
    state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Month_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, month, state;

-- ===============================================
-- 4. PRODUCT + CUSTOMER
-- ===============================================
SELECT product_key, description,
    customer_type,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Product_CustomerType
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY product_key, description, customer_type;

SELECT product_key, description,
    customer_key, customer_type,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Product_CustomerKey
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY product_key, description, customer_key, customer_type;

-- ===============================================
-- 5. PRODUCT + LOCATION
-- ===============================================
SELECT product_key, description,
    state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Product_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY product_key, description, state;

SELECT product_key, description,
    state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_Product_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY product_key, description, state, city;

-- ===============================================
-- 6. CUSTOMER + LOCATION
-- ===============================================
SELECT customer_type,
    state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_CustomerType_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY customer_type, state, city;

SELECT customer_key, customer_type,
    state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_CustomerKey_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY customer_key, customer_type, state, city;

SELECT customer_type,
    state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_CustomerType_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY customer_type, state;

SELECT customer_key, customer_type,
    state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_2D_CustomerKey_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY customer_key, customer_type, state;