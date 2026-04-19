IF OBJECT_ID('dbo.Inventory_4D_Month_Product_Store_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_4D_Month_Product_Store_City;
SELECT 
    t.year, t.quarter, t.month, -- Chiều Thời gian
    p.product_key, p.description, -- Chiều Sản phẩm
    st.store_key, st.phone_number, -- Chiều Cửa hàng 
    l.state, l.city, -- Chiều Vị trí
    SUM(i.import_quantity) AS import_quantity, -- Số lượng nhập kho
    SUM(i.export_quantity) AS export_quantity -- Số lượng xuất kho
INTO dbo.Inventory_4D_Month_Product_Store_City
FROM DW.dbo.fact_inventory i
JOIN DW.dbo.dim_time t ON i.time_key = t.time_key
JOIN DW.dbo.dim_product p ON i.product_key = p.product_key
JOIN DW.dbo.dim_store st ON i.store_key = st.store_key
JOIN DW.dbo.dim_location l ON st.location_key = l.location_key
GROUP BY t.year, t.quarter, t.month, p.product_key, p.description, st.store_key, st.phone_number, l.state, l.city;
GO
