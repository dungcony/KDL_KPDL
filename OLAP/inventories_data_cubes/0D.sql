
--  Bảng tổng hợp tất cả (Apex Cuboid)
SELECT SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_0D_All
FROM dbo.Inventory_4D_Month_Product_Store_City;
