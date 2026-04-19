IF OBJECT_ID('dbo.Sales_4D_Month_Product_CustomerKey_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_4D_Month_Product_CustomerKey_City;

SELECT 
    t.year, t.quarter, t.month, -- Chiều Thời gian
    p.product_key, p.description, -- Chiều Sản phẩm
    c.customer_key, c.customer_type, -- Chiều Khách hàng
    l.state, l.city, -- Chiều Vị trí
    SUM(s.quantity_sold) AS quantity_sold,
    SUM(s.revenue) AS revenue
INTO dbo.Sales_4D_Month_Product_CustomerKey_City
FROM DW.dbo.fact_sales s
JOIN DW.dbo.dim_time t ON s.time_key = t.time_key
JOIN DW.dbo.dim_product p ON s.product_key = p.product_key
JOIN DW.dbo.dim_customer c ON s.customer_key = c.customer_key
JOIN DW.dbo.dim_location l ON c.location_key = l.location_key
GROUP BY 
    t.year, t.quarter, t.month, 
    p.product_key, p.description, 
    c.customer_key, c.customer_type, 
    l.state, l.city;
GO