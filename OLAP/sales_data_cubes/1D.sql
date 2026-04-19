----------------------- TIME ----------------------
------------------- YEAR ----------------------
SELECT year,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_1D_Year
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year;
------------------- QUARTER ----------------------

SELECT year, quarter,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_1D_Quarter
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter;

------------------- MONTH ----------------------
SELECT year, quarter, month,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_1D_Month
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, month;

----------------------- PRODUCT -------------------

SELECT product_key, description,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_1D_Product
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY product_key, description;

----------------------- CUSTOMER ------------------

SELECT customer_type,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_1D_CustomerType
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY customer_type;

SELECT customer_key, customer_type,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_1D_CustomerKey
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY customer_key, customer_type;

----------------------- LOCATION ------------------

SELECT state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_1D_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY state;

SELECT state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_1D_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY state, city;