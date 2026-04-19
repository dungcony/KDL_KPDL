
-- 1. tính gổng sản phẩm theo cấp độ state(thành phố)
-- roll up chiều location từ city lên state
IF OBJECT_ID('dbo.Sales_4D_Month_Product_CustomerKey_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_4D_Month_Product_CustomerKey_State;
SELECT
    year, quarter, month,
    product_key, description,
    customer_key, customer_type, state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_4D_Month_Product_CustomerKey_State
FROM Sales_4D_Month_Product_CustomerKey_City
GROUP BY 
    year, quarter, month, 
    product_key, description, 
    customer_key, customer_type, state;

-- 2. Phân loại khách hàng (Du lịch vs Bưu điện)
-- roll up chiều customer từ customer_type lên customer_category
SELECT
    year, quarter, month,
    product_key, description,
    customer_type,
    state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_4D_Month_Product_CustomerType_City
FROM Sales_4D_Month_Product_CustomerKey_City
GROUP BY 
    year, quarter, month, 
    product_key, description, 
    customer_type, 
    state, city;

-- 3. Bảng tổng hợp theo Time(Month) + Product + Customer(CustomerType) + Location(State)
-- ROLL UP từ cả CustomerKey và City: Xem khách hàng loại nào, mua ở bang nào
-- ỨNG DỤNG: Phân tích thị trường quốc gia theo loại khách hàng
SELECT
    year, quarter, month,
    product_key, description,
    customer_type,
    state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_4D_Month_Product_CustomerType_State
FROM Sales_4D_Month_Product_CustomerKey_City
GROUP BY 
    year, quarter, month, 
    product_key, description, 
    customer_type, 
    state;

-- 4. Bảng tổng hợp theo Time(Quarter) + Product + Customer(CustomerKey) + Location(City)
-- ROLL UP từ Month → Quarter: Tổng hợp theo quý thay vì tháng (chi tiết về khách hàng)
-- ỨNG DỤNG: Phân tích xu hướng quý, so sánh hiệu suất giữa các quý

SELECT
    year, quarter,
    product_key, description,
    customer_key, customer_type,
    state, city,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_4D_Quarter_Product_CustomerKey_City
FROM Sales_4D_Month_Product_CustomerKey_City
GROUP BY 
    year, quarter,
    product_key, description, 
    customer_key, customer_type,
    state, city;


-- 5. Bảng tổng hợp theo Time(Quarter) + Product + Customer(CustomerKey) + Location(State)
-- ROLL UP từ Month → Quarter và City → State
-- ỨNG DỤNG: Phân tích xu hướng quý, loại bỏ chi tiết thành phố
SELECT
    year, quarter,
    product_key, description,
    customer_key, customer_type,
    state,
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_4D_Quarter_Product_CustomerKey_State
FROM Sales_4D_Month_Product_CustomerKey_City
GROUP BY 
    year, quarter,
    product_key, description, 
    customer_key, customer_type,
    state;

-- 6. Bảng tổng hợp theo Time(Quarter) + Product + Customer(CustomerType) + Location(City)
-- ROLL UP loại theo khách: xem loại khách hàng (Du lịch vs Bưu điện) thay vì ID cụ thể
-- ỨNG DỤNG: Phân tích: Khách du lịch mua gì, bưu điện mua gì - chi tiết theo quý & thành phố

IF OBJECT_ID('dbo.Sales_4D_Quarter_Product_CustomerType_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_4D_Quarter_Product_CustomerType_City;

SELECT year, quarter, product_key, description, customer_type, state, city,
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_4D_Quarter_Product_CustomerType_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, product_key, description, customer_type, state, city;

-- 7. Bảng tổng hợp theo Time(Quarter) + Product + Customer(CustomerType) + Location(State)
-- ROLL UP cả loại khách và thành phố
-- ỨNG DỤNG: So sánh doanh số loại khách ở từng bang, theo quý
SELECT year, quarter, product_key, description, customer_type, state,
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_4D_Quarter_Product_CustomerType_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, quarter, product_key, description, customer_type, state;

-- 8. Bảng tổng hợp theo Time(Year) + Product + Customer(CustomerKey) + Location(City)
SELECT year, product_key, description, customer_key, customer_type, state, city,
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_4D_Year_Product_CustomerKey_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, product_key, description, customer_key, customer_type, state, city;

-- 9. Bảng tổng hợp theo Time(Year) + Product + Customer(CustomerKey) + Location(State)
SELECT year, product_key, description, customer_key, customer_type, state,
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_4D_Year_Product_CustomerKey_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, product_key, description, customer_key, customer_type, state;

-- 10. Bảng tổng hợp theo Time(Year) + Product + Customer(CustomerType) + Location(City)
SELECT year, product_key, description, customer_type, state, city,
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_4D_Year_Product_CustomerType_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, product_key, description, customer_type, state, city;

-- 11. Bảng tổng hợp theo Time(Year) + Product + Customer(CustomerType) + Location(State)
SELECT year, product_key, description, customer_type, state,
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_4D_Year_Product_CustomerType_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City
GROUP BY year, product_key, description, customer_type, state;
