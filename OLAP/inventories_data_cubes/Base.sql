
-- BẢNG CƠ SỞ INVENTORY - Time(Month) + Product + Store + Location(City)
-- HỤC NĂNG: Khối chi tiết nhất, từ đây tạo các khối khác
-- CHIỀU: Năm/Quý/Tháng + Sản phẩm + Cửa hàng + Thành phố
-- ỨNG DỤNG: Phân tích chi tiết: Cửa hàng #5 ở Hà Nội, sản phẩm A, tháng 5 nhập bao nhiêu, xuất bao nhiêu

SELECT
    t.year, t.quarter, t.month, -- Chiều Thời gian
    p.product_key, p.description, -- Chiều Sản phẩm
    s.store_key, s.phone_number, -- Chiều cửa hàng
    l.state, l.city, -- Chiều Vị trí
    SUM(i.import_quantity) AS import_quantity,
    SUM(i.export_quantity) AS export_quantity
INTO dbo.Inventory_4D_Month_Product_Store_City
FROM DW.dbo.fact_inventory i
    JOIN DW.dbo.dim_time t ON i.time_key = t.time_key
    JOIN DW.dbo.dim_product p ON i.product_key = p.product_key
    JOIN DW.dbo.dim_store s ON i.store_key = s.store_key
    JOIN DW.dbo.dim_location l ON s.location_key = l.location_key
GROUP BY 
    t.year, t.quarter, t.month, 
    p.product_key, p.description, 
    s.store_key, s.phone_number, 
    l.state, l.city;
GO

