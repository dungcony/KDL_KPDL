--  Bảng tổng hợp tất cả (Apex Cuboid)
SELECT
    SUM(quantity_sold) AS quantity_sold,
    SUM(revenue) AS revenue
INTO dbo.Sales_0D_All
FROM dbo.Sales_4D_Month_Product_CustomerKey_City;