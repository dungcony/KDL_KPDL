USE OLAP;
GO

/*
===============================================
GIẢI THÍCH CÁC KHỐI DỮ LIỆU OLAP (DATA CUBES)
===============================================

I. PHẦN SALES (Bảng 1-72): Phân tích doanh số bán hàng
   Mục đích: Tổng hợp doanh số bán hàng (số lượng, doanh thu) từ nhiều góc độ khác nhau
   
   A. KHỐI 4 CHIỀU (4D Cubes) - Bảng 1-12:
      Cấu trúc: Time (Năm/Quý/Tháng) + Sản phẩm + Khách hàng + Vị trí
      Ứng dụng: Phân tích toàn diện doanh số theo tất cả các chiều
      Ví dụ: Doanh số tháng 1 năm 2024, sản phẩm A, khách hàng có ID 5, ở thành phố HN
      Các bảng này là BASE CUBE (khối cơ sở) được tạo trực tiếp từ fact_sales
      Các khối khác được tạo từ bảng này bằng cách GROUP BY kết hợp các chiều

   B. KHỐI 3 CHIỀU (3D Cubes) - Bảng 13-40:
      Cấu trúc: Loại bỏ 1 chiều so với 4D cube
      Ứng dụng: Phân tích khi chúng ta ROLL UP (cuộn lên tổng hợp)
      Ví dụ:
        - Khách hàng theo loại (du lịch/bưu điện) thay vì ID cụ thể
        - Tổng hợp theo thành phố thay vì chi tiết từng cửa hàng
        - Xóa chiều khách hàng để thấy xu hướng sản phẩm chung

   C. KHỐI 2 CHIỀU (2D Cubes) - Bảng 41-63:
      Cấu trúc: Chỉ giữ lại 2 chiều phân tích
      Ứng dụng: Phân tích mối quan hệ giữa 2 yếu tố chính
      Ví dụ: Doanh số theo Thời gian x Sản phẩm, hoặc Thời gian x Vị trí
      Dùng cho biểu đồ 2 chiều (bảng chéo)

   D. KHỐI 1 CHIỀU (1D Cubes) - Bảng 64-71:
      Cấu trúc: Tổng hợp theo một chiều duy nhất
      Ứng dụng: Nhìn tổng quan từ một góc độ
      Ví dụ: Tổng doanh số theo năm, hoặc theo sản phẩm

   E. KHỐI TỔNG (0D Cube) - Bảng 72 (Apex Cuboid):
      Cấu trúc: Không có chiều nào, chỉ là một giá trị tổng
      Ứng dụng: Tổng doanh số kinh doanh toàn bộ

II. PHẦN INVENTORY (Bảng 73-120): Phân tích tồn kho
    Mục đích: Tổng hợp nhập/xuất kho hàng từ nhiều góc độ
    
    A. KHỐI 4 CHIỀU - Bảng 73-78:
       Cấu trúc: Time + Sản phẩm + Cửa hàng + Vị trí
       Ứng dụng: Theo dõi nhập xuất chi tiết từng cửa hàng
       Ví dụ: Tháng 5, sản phẩm B, cửa hàng số 10, tại TP Hồ Chí Minh
              có nhập 100 cái, xuất 85 cái

    B. KHỐI 3 CHIỀU - Bảng 79-95:
       Ứng dụng: Roll up để xem khuynh hướng tồn kho ở mức cao hơn
       
    C. KHỐI 2 CHIỀU - Bảng 96-112:
       Ứng dụng: Phân tích mối liên hệ giữa 2 yếu tố tồn kho
       
    D. KHỐI 1 CHIỀU - Bảng 113-119:
       Ứng dụng: Tổng nhập/xuất theo từng chiều
       
    E. KHỐI TỔNG - Bảng 120:
       Ứng dụng: Tổng nhập/xuất kho toàn công ty

CÁC PHÉP TOÁN OLAP ỨNG DỤNG:
1. DRILL DOWN (Khoan sâu): Year → Quarter → Month (chi tiết hóa)
2. ROLL UP (Cuộn lên): Month → Quarter → Year (tổng hợp)
3. SLICE & DICE (Cắt lát & chia miếng): Lọc dữ liệu theo điều kiện
4. PIVOT (Xoay): Thay đổi vị trí các chiều trên bảng

BẢNG TÓM TẮT NHANH:
┌─────────────────────────────────────────────────────────────────────────┐
│                      SALES DATA CUBES (Bảng 1-72)                       │
├──────┬──────────────────────────────────────┬─────────────┬─────────────┤
│ ID   │ Tên Bảng / Cấu Trúc                  │ Chiều       │ Ứng Dụng    │
├──────┼──────────────────────────────────────┼─────────────┼─────────────┤
│1-4  │ 4D: Time(M/Q) + Prod + Cust + Loc    │ 4 chiều     │ Chi tiết    │
│9-12 │ 4D: Time(Y) + Prod + Cust + Loc     │ 4 chiều     │ Năm         │
│13-4 │ 3D: Loại bỏ 1 chiều                 │ 3 chiều     │ Roll up     │
│41-63│ 2D: Chỉ 2 chiều                     │ 2 chiều     │ Biểu đồ     │
│64-71│ 1D: 1 chiều                         │ 1 chiều     │ Tổng quát   │
│ 72  │ 0D: Tổng cộng (Apex Cuboid)         │ 0 chiều     │ 1 con số    │
├──────┴──────────────────────────────────────┴─────────────┴─────────────┤
│              INVENTORY DATA CUBES (Bảng 73-120)                         │
├──────┬──────────────────────────────────────┬─────────────┬─────────────┤
│73-78│ 4D: Time(M/Q/Y) + Prod + Store + Loc │ 4 chiều     │ Tồn kho     │
│79-95│ 3D: Roll up tồn kho                  │ 3 chiều     │ Phân tích   │
│96-112 │ 2D: Nhập/xuất vs yếu tố            │ 2 chiều     │ Biểu đồ     │
│113-119 │ 1D: Theo từng chiều                │ 1 chiều     │ Tóm tắt     │
│ 120  │ 0D: Tổng nhập/xuất (Apex Cuboid)   │ 0 chiều     │ 1 con số    │
└──────┴──────────────────────────────────────┴─────────────┴─────────────┘

CHIỀU (DIMENSIONS) CHÍNH:
- Time: Year (Năm) > Quarter (Quý) > Month (Tháng)
- Product: Mã sản phẩm & Mô tả
- Customer: CustomerKey (ID cụ thể) & CustomerType (Loại: Du lịch/Bưu điện)
- Location: State (Bang) > City (Thành phố)
- Store: Store ID & Phone (Dùng cho Inventory)

MỘT SỐ CÂU HỎI PHÂN TÍCH MẪU:
- Doanh số từng tháng, từng sản phẩm? → Dùng bảng 2D_Month_Product
- Khách du lịch vs bưu điện mua bao nhiêu? → Dùng bảng 3D với CustomerType
- Cửa hàng nào bán chạy nhất? → Dùng bảng Inventory với Store
- Xu hướng doanh số qua các năm? → Dùng bảng 1D_Year

===============================================
*/

-- 1. Bảng tổng hợp theo Time(Month) + Product + Customer(CustomerKey) + Location(City)
-- HỤC NĂNG: Khối cơ sở (Base Cube) cho Sales - chứa chi tiết nhất
-- CHIỀU: Thời gian tháng + Sản phẩm + Khách hàng cụ thể + Thành phố
-- ỨNG DỤNG: Drill down phân tích chi tiết toàn bộ doanh số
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

/*
================================================================================
                    KHỐI 4 CHIỀU (4D SALES CUBES) - Bảng 2-4
Tạo các biến thể của base cube bằng cách loại bỏ từng chiều nhỏ nhất:
- Loại bỏ thành phố chi tiết → chỉ giữ Bang (State)
- Loại bỏ khách hàng cụ thể → chỉ giữ loại khách hàng
Mục đích: Hỗ trợ các mức độ tổng hợp khác nhau mà không cần tính toán lại từ đầu
================================================================================
*/

-- 2. Bảng tổng hợp theo Time(Month) + Product + Customer(CustomerKey) + Location(State)
-- ROLL UP từ City → State: Tổng hợp doanh số theo Bang thay vì chi tiết từng Thành phố
-- ỨNG DỤNG: Phân tích xu hướng bán hàng ở cấp độ Bang
IF OBJECT_ID('dbo.Sales_4D_Month_Product_CustomerKey_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_4D_Month_Product_CustomerKey_State;
SELECT 
    year, quarter, month, 
    product_key, description, 
    customer_key, customer_type, state,
    SUM(quantity_sold) AS quantity_sold, 
    SUM(revenue) AS revenue
INTO dbo.Sales_4D_Month_Product_CustomerKey_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY 
    year, quarter, month, 
    product_key, description, 
    customer_key, customer_type, state;

-- 3. Bảng tổng hợp theo Time(Month) + Product + Customer(CustomerType) + Location(City)
-- ROLL UP từ CustomerKey → CustomerType: Phân loại khách hàng (Du lịch vs Bưu điện)
-- ỨNG DỤNG: So sánh doanh số giữa hai loại khách hàng, theo Thành phố
IF OBJECT_ID('dbo.Sales_4D_Month_Product_CustomerType_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_4D_Month_Product_CustomerType_City;
SELECT year, quarter, month, product_key, description, customer_type, state, city,
       SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_4D_Month_Product_CustomerType_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, month, product_key, description, customer_type, state, city;

-- 4. Bảng tổng hợp theo Time(Month) + Product + Customer(CustomerType) + Location(State)
-- ROLL UP từ cả CustomerKey và City: Xem khách hàng loại nào, mua ở bang nào
-- ỨNG DỤNG: Phân tích thị trường quốc gia theo loại khách hàng
IF OBJECT_ID('dbo.Sales_4D_Month_Product_CustomerType_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_4D_Month_Product_CustomerType_State;
SELECT year, quarter, month, product_key, description, customer_type, state,
       SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_4D_Month_Product_CustomerType_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, month, product_key, description, customer_type, state;

-- 5. Bảng tổng hợp theo Time(Quarter) + Product + Customer(CustomerKey) + Location(City)
-- ROLL UP từ Month → Quarter: Tổng hợp theo quý thay vì tháng (chi tiết về khách hàng)
-- ỨNG DỤNG: Phân tích xu hướng quý, so sánh hiệu suất giữa các quý
IF OBJECT_ID('dbo.Sales_4D_Quarter_Product_CustomerKey_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_4D_Quarter_Product_CustomerKey_City;
SELECT year, quarter, product_key, description, customer_key, customer_type, state, city,
       SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_4D_Quarter_Product_CustomerKey_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, product_key, description, customer_key, customer_type, state, city;

-- 6. Bảng tổng hợp theo Time(Quarter) + Product + Customer(CustomerKey) + Location(State)
-- ROLL UP từ Month → Quarter và City → State
-- ỨNG DỤNG: Phân tích xu hướng quý, loại bỏ chi tiết thành phố
IF OBJECT_ID('dbo.Sales_4D_Quarter_Product_CustomerKey_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_4D_Quarter_Product_CustomerKey_State;
SELECT year, quarter, product_key, description, customer_key, customer_type, state,
        SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_4D_Quarter_Product_CustomerKey_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, product_key, description, customer_key, customer_type, state;

-- 7. Bảng tổng hợp theo Time(Quarter) + Product + Customer(CustomerType) + Location(City)
-- ROLL UP loại theo khách: xem loại khách hàng (Du lịch vs Bưu điện) thay vì ID cụ thể
-- ỨNG DỤNG: Phân tích: Khách du lịch mua gì, bưu điện mua gì - chi tiết theo quý & thành phố
IF OBJECT_ID('dbo.Sales_4D_Quarter_Product_CustomerType_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_4D_Quarter_Product_CustomerType_City;
SELECT year, quarter, product_key, description, customer_type, state, city,
       SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_4D_Quarter_Product_CustomerType_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, product_key, description, customer_type, state, city;

-- 8. Bảng tổng hợp theo Time(Quarter) + Product + Customer(CustomerType) + Location(State)
-- ROLL UP cả loại khách và thành phố
-- ỨNG DỤNG: So sánh doanh số loại khách ở từng bang, theo quý
IF OBJECT_ID('dbo.Sales_4D_Quarter_Product_CustomerType_State', 'U') IS NOT NULL 
DROP TABLE dbo.Sales_4D_Quarter_Product_CustomerType_State;
SELECT year, quarter, product_key, description, customer_type, state,
       SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_4D_Quarter_Product_CustomerType_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, product_key, description, customer_type, state;

-- 9-12: 4D CUBES THEO NĂM - ROLL UP từ Month/Quarter → Year
-- Ứng dụng: Phân tích xu hướng dài hạn, so sánh hiệu suất giữa các năm
-- Ví dụ: Năm 2024 bán được bao nhiêu so với 2023? Chi tiết theo sản phẩm & khách

-- 9. Bảng tổng hợp theo Time(Year) + Product + Customer(CustomerKey) + Location(City)
IF OBJECT_ID('dbo.Sales_4D_Year_Product_CustomerKey_City', 'U') IS NOT NULL 
DROP TABLE dbo.Sales_4D_Year_Product_CustomerKey_City;
SELECT year, product_key, description, customer_key, customer_type, state, city,
       SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_4D_Year_Product_CustomerKey_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, product_key, description, customer_key, customer_type, state, city;

-- 10. Bảng tổng hợp theo Time(Year) + Product + Customer(CustomerKey) + Location(State)
IF OBJECT_ID('dbo.Sales_4D_Year_Product_CustomerKey_State', 'U') IS NOT NULL 
DROP TABLE dbo.Sales_4D_Year_Product_CustomerKey_State;
SELECT year, product_key, description, customer_key, customer_type, state,
       SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_4D_Year_Product_CustomerKey_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, product_key, description, customer_key, customer_type, state;

-- 11. Bảng tổng hợp theo Time(Year) + Product + Customer(CustomerType) + Location(City)
IF OBJECT_ID('dbo.Sales_4D_Year_Product_CustomerType_City', 'U') IS NOT NULL 
DROP TABLE dbo.Sales_4D_Year_Product_CustomerType_City;
SELECT year, product_key, description, customer_type, state, city,
       SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_4D_Year_Product_CustomerType_City
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, product_key, description, customer_type, state, city;

-- 12. Bảng tổng hợp theo Time(Year) + Product + Customer(CustomerType) + Location(State)
IF OBJECT_ID('dbo.Sales_4D_Year_Product_CustomerType_State', 'U') IS NOT NULL 
DROP TABLE dbo.Sales_4D_Year_Product_CustomerType_State;
SELECT year, product_key, description, customer_type, state,
       SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_4D_Year_Product_CustomerType_State
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, product_key, description, customer_type, state;

GO

/*
================================================================================
                    KHỐI 3 CHIỀU (3D SALES CUBES) - Bảng 13-40
Loại bỏ một chiều hoàn toàn so với 4D cubes:
- Xóa chiều Thời gian → chỉ giữ Sản phẩm + Khách + Vị trí
- Xóa chiều Sản phẩm → chỉ giữ Thời gian + Khách + Vị trí
- Xóa chiều Vị trí → chỉ giữ Thời gian + Sản phẩm + Khách
Mục đích: Phân tích tập trung vào 3 yếu tố chính, bỏ qua các yếu tố khác
================================================================================
*/

-- 13-14: Year + Product + Customer (loại bỏ vị trí)
IF OBJECT_ID('dbo.Sales_3D_Year_Product_CustomerType', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Year_Product_CustomerType;
SELECT year, product_key, description, customer_type, 
       SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Year_Product_CustomerType 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, product_key, description, customer_type;

-- 14. Bảng tổng hợp theo Time(Year) + Product + Customer(CustomerKey)
IF OBJECT_ID('dbo.Sales_3D_Year_Product_CustomerKey', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Year_Product_CustomerKey;
SELECT year, product_key, description, customer_key, customer_type, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Year_Product_CustomerKey 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, product_key, description, customer_key, customer_type;

-- 15. Bảng tổng hợp theo Time(Quarter) + Product + Customer(CustomerType)
IF OBJECT_ID('dbo.Sales_3D_Quarter_Product_CustomerType', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Quarter_Product_CustomerType;
SELECT year, quarter, product_key, description, customer_type, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Quarter_Product_CustomerType 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, product_key, description, customer_type;

-- 16. Bảng tổng hợp theo Time(Month) + Product + Customer(CustomerKey)
IF OBJECT_ID('dbo.Sales_3D_Month_Product_CustomerKey', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Month_Product_CustomerKey;
SELECT year, quarter, month, product_key, description, customer_key, customer_type, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Month_Product_CustomerKey 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, month, product_key, description, customer_key, customer_type;

-- 17. Bảng tổng hợp theo Time(Quarter) + Product + Customer(CustomerKey)
IF OBJECT_ID('dbo.Sales_3D_Quarter_Product_CustomerKey', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Quarter_Product_CustomerKey;
SELECT year, quarter, product_key, description, customer_key, customer_type, 
       SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Quarter_Product_CustomerKey 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, product_key, description, customer_key, customer_type;

-- 18. Bảng tổng hợp theo Time(Month) + Product + Customer(CustomerType)
IF OBJECT_ID('dbo.Sales_3D_Month_Product_CustomerType', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Month_Product_CustomerType;
SELECT year, quarter, month, product_key, description, customer_type, 
       SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Month_Product_CustomerType 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, month, product_key, description, customer_type;

-- 19. Bảng tổng hợp theo Time(Year) + Product + Location(City)
IF OBJECT_ID('dbo.Sales_3D_Year_Product_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Year_Product_City;
SELECT year, product_key, description, state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Year_Product_City FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, product_key, description, state, city;

-- 20. Bảng tổng hợp theo Time(Year) + Product + Location(State)
IF OBJECT_ID('dbo.Sales_3D_Year_Product_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Year_Product_State;
SELECT year, product_key, description, state, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Year_Product_State FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, product_key, description, state;

-- 21. Bảng tổng hợp theo Time(Month) + Product + Location(City)
IF OBJECT_ID('dbo.Sales_3D_Month_Product_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Month_Product_City;
SELECT year, quarter, month, product_key, description, state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Month_Product_City FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, month, product_key, description, state, city;

-- 22. Bảng tổng hợp theo Time(Quarter) + Product + Location(State)
IF OBJECT_ID('dbo.Sales_3D_Quarter_Product_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Quarter_Product_State;
SELECT year, quarter, product_key, description, state, 
       SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Quarter_Product_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, product_key, description, state;

-- 23. Bảng tổng hợp theo Time(Quarter) + Product + Location(City)
IF OBJECT_ID('dbo.Sales_3D_Quarter_Product_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Quarter_Product_City;
SELECT year, quarter, product_key, description, state, city, 
       SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Quarter_Product_City 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, product_key, description, state, city;

-- 24. Bảng tổng hợp theo Time(Month) + Product + Location(State)
IF OBJECT_ID('dbo.Sales_3D_Month_Product_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Month_Product_State;
SELECT year, quarter, month, product_key, description, state, 
       SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Month_Product_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, month, product_key, description, state;

-- 25. Bảng tổng hợp theo Time(Year) + Customer(CustomerType) + Location(City)
IF OBJECT_ID('dbo.Sales_3D_Year_CustomerType_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Year_CustomerType_City;
SELECT year, customer_type, state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Year_CustomerType_City 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, customer_type, state, city;

-- 26. Bảng tổng hợp theo Time(Month) + Customer(CustomerKey) + Location(City)
IF OBJECT_ID('dbo.Sales_3D_Month_CustomerKey_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Month_CustomerKey_City;
SELECT year, quarter, month, customer_key, customer_type, state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Month_CustomerKey_City 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, month, customer_key, customer_type, state, city;

-- 27. Bảng tổng hợp theo Time(Year) + Customer(CustomerType) + Location(State)
IF OBJECT_ID('dbo.Sales_3D_Year_CustomerType_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Year_CustomerType_State;
SELECT year, customer_type, state, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Year_CustomerType_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, customer_type, state;

-- 28. Bảng tổng hợp theo Time(Year) + Customer(CustomerKey) + Location(City)
IF OBJECT_ID('dbo.Sales_3D_Year_CustomerKey_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Year_CustomerKey_City;
SELECT year, customer_key, customer_type, state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Year_CustomerKey_City 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, customer_key, customer_type, state, city;

-- 29. Bảng tổng hợp theo Time(Year) + Customer(CustomerKey) + Location(State)
IF OBJECT_ID('dbo.Sales_3D_Year_CustomerKey_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Year_CustomerKey_State;
SELECT year, customer_key, customer_type, state, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Year_CustomerKey_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, customer_key, customer_type, state;

-- 30. Bảng tổng hợp theo Time(Quarter) + Customer(CustomerType) + Location(City)
IF OBJECT_ID('dbo.Sales_3D_Quarter_CustomerType_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Quarter_CustomerType_City;
SELECT year, quarter, customer_type, state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Quarter_CustomerType_City 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, customer_type, state, city;

-- 31. Bảng tổng hợp theo Time(Quarter) + Customer(CustomerType) + Location(State)
IF OBJECT_ID('dbo.Sales_3D_Quarter_CustomerType_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Quarter_CustomerType_State;
SELECT year, quarter, customer_type, state, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Quarter_CustomerType_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, customer_type, state;

-- 32. Bảng tổng hợp theo Time(Quarter) + Customer(CustomerKey) + Location(City)
IF OBJECT_ID('dbo.Sales_3D_Quarter_CustomerKey_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Quarter_CustomerKey_City;
SELECT year, quarter, customer_key, customer_type, state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Quarter_CustomerKey_City 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, customer_key, customer_type, state, city;

-- 33. Bảng tổng hợp theo Time(Quarter) + Customer(CustomerKey) + Location(State)
IF OBJECT_ID('dbo.Sales_3D_Quarter_CustomerKey_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Quarter_CustomerKey_State;
SELECT year, quarter, customer_key, customer_type, state, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Quarter_CustomerKey_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, customer_key, customer_type, state;

-- 34. Bảng tổng hợp theo Time(Month) + Customer(CustomerType) + Location(City)
IF OBJECT_ID('dbo.Sales_3D_Month_CustomerType_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Month_CustomerType_City;
SELECT year, quarter, month, customer_type, state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Month_CustomerType_City 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, month, customer_type, state, city;

-- 35. Bảng tổng hợp theo Time(Month) + Customer(CustomerType) + Location(State)
IF OBJECT_ID('dbo.Sales_3D_Month_CustomerType_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Month_CustomerType_State;
SELECT year, quarter, month, customer_type, state, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Month_CustomerType_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, month, customer_type, state;

-- 36. Bảng tổng hợp theo Time(Month) + Customer(CustomerKey) + Location(State)
IF OBJECT_ID('dbo.Sales_3D_Month_CustomerKey_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Month_CustomerKey_State;
SELECT year, quarter, month, customer_key, customer_type, state, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Month_CustomerKey_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, month, customer_key, customer_type, state;

-- 37. Bảng tổng hợp theo Product + Customer(CustomerType) + Location(City)
IF OBJECT_ID('dbo.Sales_3D_Product_CustomerType_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Product_CustomerType_City;
SELECT product_key, description, customer_type, state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Product_CustomerType_City 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY product_key, description, customer_type, state, city;

-- 38. Bảng tổng hợp theo Product + Customer(CustomerType) + Location(State)
IF OBJECT_ID('dbo.Sales_3D_Product_CustomerType_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Product_CustomerType_State;
SELECT product_key, description, customer_type, state, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Product_CustomerType_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY product_key, description, customer_type, state;

-- 39. Bảng tổng hợp theo Product + Customer(CustomerKey) + Location(City)
IF OBJECT_ID('dbo.Sales_3D_Product_CustomerKey_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Product_CustomerKey_City;
SELECT product_key, description, customer_key, customer_type, state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Product_CustomerKey_City 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY product_key, description, customer_key, customer_type, state, city;

-- 40. Bảng tổng hợp theo Product + Customer(CustomerKey) + Location(State)
IF OBJECT_ID('dbo.Sales_3D_Product_CustomerKey_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_3D_Product_CustomerKey_State;
SELECT product_key, description, customer_key, customer_type, state, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_3D_Product_CustomerKey_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY product_key, description, customer_key, customer_type, state;

-- 41. Bảng tổng hợp theo Time(Year) + Product
IF OBJECT_ID('dbo.Sales_2D_Year_Product', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Year_Product;
SELECT year, product_key, description, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Year_Product 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, product_key, description;

-- 42. Bảng tổng hợp theo Time(Quarter) + Product
IF OBJECT_ID('dbo.Sales_2D_Quarter_Product', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Quarter_Product;
SELECT year, quarter, product_key, description, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Quarter_Product 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, product_key, description;

-- 43. Bảng tổng hợp theo Time(Month) + Product
IF OBJECT_ID('dbo.Sales_2D_Month_Product', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Month_Product;
SELECT year, quarter, month, product_key, description, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Month_Product 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, month, product_key, description;

-- 44. Bảng tổng hợp theo Time(Year) + Customer(CustomerType)
IF OBJECT_ID('dbo.Sales_2D_Year_CustomerType', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Year_CustomerType;
SELECT year, customer_type, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Year_CustomerType 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, customer_type;

-- 45. Bảng tổng hợp theo Time(Year) + Customer(CustomerKey)
IF OBJECT_ID('dbo.Sales_2D_Year_CustomerKey', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Year_CustomerKey;
SELECT year, customer_key, customer_type, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Year_CustomerKey 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, customer_key, customer_type;

-- 46. Bảng tổng hợp theo Time(Month) + Customer(CustomerKey)
IF OBJECT_ID('dbo.Sales_2D_Month_CustomerKey', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Month_CustomerKey;
SELECT year, quarter, month, customer_key, customer_type, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Month_CustomerKey 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, month, customer_key, customer_type;

-- 47. Bảng tổng hợp theo Time(Quarter) + Customer(CustomerType)
IF OBJECT_ID('dbo.Sales_2D_Quarter_CustomerType', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Quarter_CustomerType;
SELECT year, quarter, customer_type, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Quarter_CustomerType 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, customer_type;

-- 48. Bảng tổng hợp theo Time(Quarter) + Customer(CustomerKey)
IF OBJECT_ID('dbo.Sales_2D_Quarter_CustomerKey', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Quarter_CustomerKey;
SELECT year, quarter, customer_key, customer_type, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Quarter_CustomerKey 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, customer_key, customer_type;

-- 49. Bảng tổng hợp theo Time(Month) + Customer(CustomerType)
IF OBJECT_ID('dbo.Sales_2D_Month_CustomerType', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Month_CustomerType;
SELECT year, quarter, month, customer_type, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Month_CustomerType 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, month, customer_type;

-- 50. Bảng tổng hợp theo Time(Year) + Location(City)
IF OBJECT_ID('dbo.Sales_2D_Year_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Year_City;
SELECT year, state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Year_City 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, state, city;

-- 51. Bảng tổng hợp theo Time(Year) + Location(State)
IF OBJECT_ID('dbo.Sales_2D_Year_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Year_State;
SELECT year, state, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Year_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, state;

-- 52. Bảng tổng hợp theo Time(Quarter) + Location(City)
IF OBJECT_ID('dbo.Sales_2D_Quarter_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Quarter_City;
SELECT year, quarter, state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Quarter_City 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, state, city;

-- 53. Bảng tổng hợp theo Time(Quarter) + Location(State)
IF OBJECT_ID('dbo.Sales_2D_Quarter_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Quarter_State;
SELECT year, quarter, state, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Quarter_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, state;

-- 54. Bảng tổng hợp theo Time(Month) + Location(City)
IF OBJECT_ID('dbo.Sales_2D_Month_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Month_City;
SELECT year, quarter, month, state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Month_City 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, month, state, city;

-- 55. Bảng tổng hợp theo Time(Month) + Location(State)
IF OBJECT_ID('dbo.Sales_2D_Month_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Month_State;
SELECT year, quarter, month, state, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Month_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, month, state;

-- 56. Bảng tổng hợp theo Product + Customer(CustomerType)
IF OBJECT_ID('dbo.Sales_2D_Product_CustomerType', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Product_CustomerType;
SELECT product_key, description, customer_type, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Product_CustomerType 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY product_key, description, customer_type;

-- 57. Bảng tổng hợp theo Product + Customer(CustomerKey)
IF OBJECT_ID('dbo.Sales_2D_Product_CustomerKey', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Product_CustomerKey;
SELECT product_key, description, customer_key, customer_type, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Product_CustomerKey 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY product_key, description, customer_key, customer_type;

-- 58. Bảng tổng hợp theo Product + Location(State)
IF OBJECT_ID('dbo.Sales_2D_Product_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Product_State;
SELECT product_key, description, state, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Product_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY product_key, description, state;

-- 59. Bảng tổng hợp theo Product + Location(City)
IF OBJECT_ID('dbo.Sales_2D_Product_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_Product_City;
SELECT product_key, description, state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_Product_City 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY product_key, description, state, city;

-- 60. Bảng tổng hợp theo Customer(CustomerType) + Location(City)
IF OBJECT_ID('dbo.Sales_2D_CustomerType_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_CustomerType_City;
SELECT customer_type, state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_CustomerType_City 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY customer_type, state, city;

-- 61. Bảng tổng hợp theo Customer(CustomerKey) + Location(City)
IF OBJECT_ID('dbo.Sales_2D_CustomerKey_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_CustomerKey_City;
SELECT customer_key, customer_type, state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_CustomerKey_City 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY customer_key, customer_type, state, city;

-- 62. Bảng tổng hợp theo Customer(CustomerType) + Location(State)
IF OBJECT_ID('dbo.Sales_2D_CustomerType_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_CustomerType_State;
SELECT customer_type, state, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_CustomerType_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY customer_type, state;

-- 63. Bảng tổng hợp theo Customer(CustomerKey) + Location(State)
IF OBJECT_ID('dbo.Sales_2D_CustomerKey_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_2D_CustomerKey_State;
SELECT customer_key, customer_type, state, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_2D_CustomerKey_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY customer_key, customer_type, state;

-- 64. Bảng tổng hợp theo Time(Year)
IF OBJECT_ID('dbo.Sales_1D_Year', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_1D_Year;
SELECT year, SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_1D_Year 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year;

-- 65. Bảng tổng hợp theo Time(Quarter)
IF OBJECT_ID('dbo.Sales_1D_Quarter', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_1D_Quarter;
SELECT year, quarter, SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_1D_Quarter   
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter;

-- 66. Bảng tổng hợp theo Time(Month)
IF OBJECT_ID('dbo.Sales_1D_Month', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_1D_Month;
SELECT year, quarter, month, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_1D_Month 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY year, quarter, month;

-- 67. Bảng tổng hợp theo Product
IF OBJECT_ID('dbo.Sales_1D_Product', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_1D_Product;
SELECT product_key, description, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_1D_Product 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY product_key, description;

-- 68. Bảng tổng hợp theo Customer(CustomerType)
IF OBJECT_ID('dbo.Sales_1D_CustomerType', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_1D_CustomerType;
SELECT customer_type, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_1D_CustomerType 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY customer_type;

-- 69. Bảng tổng hợp theo Customer(CustomerKey)
IF OBJECT_ID('dbo.Sales_1D_CustomerKey', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_1D_CustomerKey;
SELECT customer_key, customer_type, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_1D_CustomerKey 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY customer_key, customer_type;

-- 70. Bảng tổng hợp theo Location(State)
IF OBJECT_ID('dbo.Sales_1D_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_1D_State;
SELECT state, SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_1D_State 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY state;

-- 71. Bảng tổng hợp theo Location(City)
IF OBJECT_ID('dbo.Sales_1D_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_1D_City;
SELECT state, city, 
    SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_1D_City 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City 
GROUP BY state, city;

-- 72. Bảng tổng hợp tất cả (Apex Cuboid)
IF OBJECT_ID('dbo.Sales_0D_All', 'U') IS NOT NULL 
    DROP TABLE dbo.Sales_0D_All;
SELECT SUM(quantity_sold) AS quantity_sold, SUM(revenue) AS revenue
INTO dbo.Sales_0D_All 
FROM dbo.Sales_4D_Month_Product_CustomerKey_City;

/*
================================================================================
                    PHẦN 2: KHỐI DỮ LIỆU INVENTORY (Bảng 73-120)
================================================================================
MỤC ĐÍCH: Phân tích nhập (import) & xuất (export) hàng hóa từ kho
TRƯỜNG DỮ LIỆU CHÍNH: 
- import_quantity: Số lượng nhập vào kho
- export_quantity: Số lượng xuất ra bán cho khách
CHIỀU PHÂN TÍCH: Time + Product + Store + Location (tương tự Sales)

BẢNG CƠ SỞ (BASE CUBE): Inventory_4D_Month_Product_Store_City
Từ đây tạo các khối khác bằng ROLL UP:
- Loại bỏ thành phố: chỉ giữ Bang
- Loại bỏ tháng: tổng hợp theo quý/năm
- Loại bỏ cửa hàng: tổng hợp theo thành phố/bang

ỨNG DỤNG: 
- Theo dõi tồn kho bằng nhập/xuất
- Phân tích hiệu suất bán hàng của từng cửa hàng
- Dự báo nhu cầu hàng hóa
- Quản lý giao thương giữa các cửa hàng

================================================================================
*/

-- 73. BẢNG CƠ SỞ INVENTORY - Time(Month) + Product + Store + Location(City)
-- HỤC NĂNG: Khối chi tiết nhất, từ đây tạo các khối khác
-- CHIỀU: Năm/Quý/Tháng + Sản phẩm + Cửa hàng + Thành phố
-- ỨNG DỤNG: Phân tích chi tiết: Cửa hàng #5 ở Hà Nội, sản phẩm A, tháng 5 nhập bao nhiêu, xuất bao nhiêu
IF OBJECT_ID('dbo.Inventory_4D_Month_Product_Store_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_4D_Month_Product_Store_City;
SELECT 
    t.year, t.quarter, t.month, -- Chiều Thời gian
    p.product_key, p.description, -- Chiều Sản phẩm
    st.store_key, st.phone_number, -- Chiều Cửa hàng 
    l.state, l.city, -- Chiều Vị trí
    SUM(i.import_quantity) AS import_quantity,
    SUM(i.export_quantity) AS export_quantity
INTO dbo.Inventory_4D_Month_Product_Store_City
FROM DW.dbo.fact_inventory i
JOIN DW.dbo.dim_time t ON i.time_key = t.time_key
JOIN DW.dbo.dim_product p ON i.product_key = p.product_key
JOIN DW.dbo.dim_store st ON i.store_key = st.store_key
JOIN DW.dbo.dim_location l ON st.location_key = l.location_key
GROUP BY t.year, t.quarter, t.month, p.product_key, p.description, st.store_key, st.phone_number, l.state, l.city;
GO

-- 74-76: INVENTORY 4D CUBES - Các biến thể tổng hợp từ bảng 73
-- ROLL UP: Month→Quarter, City→State, để hỗ trợ các mức phân tích khác nhau
-- Ứng dụng: Phân tích xu hướng nhập/xuất theo quý, theo bang cho từng cửa hàng

-- 74. Time(Month) + Product + Store + Location(State): Tổng hợp theo Bang thay vì Thành phố
IF OBJECT_ID('dbo.Inventory_4D_Month_Product_Store_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_4D_Month_Product_Store_State;
SELECT year, quarter, month, product_key, description, store_key, phone_number, state, 
       SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_4D_Month_Product_Store_State 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, month, product_key, description, store_key, phone_number, state;

-- 75. Bảng tổng hợp theo Time(Quarter) + Product + Store + Location(City)
IF OBJECT_ID('dbo.Inventory_4D_Quarter_Product_Store_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_4D_Quarter_Product_Store_City;
SELECT year, quarter, product_key, description, store_key, phone_number, state, city, 
       SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_4D_Quarter_Product_Store_City 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, product_key, description, store_key, phone_number, state, city;

-- 76. Bảng tổng hợp theo Time(Quarter) + Product + Store + Location(State)
IF OBJECT_ID('dbo.Inventory_4D_Quarter_Product_Store_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_4D_Quarter_Product_Store_State;
SELECT year, quarter, product_key, description, store_key, phone_number, state, 
       SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_4D_Quarter_Product_Store_State 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, product_key, description, store_key, phone_number, state;

-- 77. Bảng tổng hợp theo Time(Year) + Product + Store + Location(City)
IF OBJECT_ID('dbo.Inventory_4D_Year_Product_Store_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_4D_Year_Product_Store_City;
SELECT year, product_key, description, store_key, phone_number, state, city, 
       SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_4D_Year_Product_Store_City 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, product_key, description, store_key, phone_number, state, city;

-- 78. Bảng tổng hợp theo Time(Year) + Product + Store + Location(State)
IF OBJECT_ID('dbo.Inventory_4D_Year_Product_Store_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_4D_Year_Product_Store_State;
SELECT year, product_key, description, store_key, phone_number, state, 
       SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_4D_Year_Product_Store_State 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, product_key, description, store_key, phone_number, state;

-- 79. Bảng tổng hợp theo Time(Year) + Product + Store
IF OBJECT_ID('dbo.Inventory_3D_Year_Product_Store', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Year_Product_Store;
SELECT year, product_key, description, store_key, phone_number, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Year_Product_Store 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, product_key, description, store_key, phone_number;

-- 80. Bảng tổng hợp theo Time(Quarter) + Product + Store
IF OBJECT_ID('dbo.Inventory_3D_Quarter_Product_Store', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Quarter_Product_Store;
SELECT year, quarter, product_key, description, store_key, phone_number, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Quarter_Product_Store 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, product_key, description, store_key, phone_number;

-- 81. Bảng tổng hợp theo Time(Month) + Product + Store
IF OBJECT_ID('dbo.Inventory_3D_Month_Product_Store', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Month_Product_Store;
SELECT year, quarter, month, product_key, description, store_key, phone_number, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Month_Product_Store 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, month, product_key, description, store_key, phone_number;

-- 82. Bảng tổng hợp theo Time(Year) + Product + Location(City)
IF OBJECT_ID('dbo.Inventory_3D_Year_Product_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Year_Product_City;
SELECT year, product_key, description, state, city, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Year_Product_City 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, product_key, description, state, city;

-- 83. Bảng tổng hợp theo Time(Year) + Product + Location(State)
IF OBJECT_ID('dbo.Inventory_3D_Year_Product_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Year_Product_State;
SELECT year, product_key, description, state, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Year_Product_State 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, product_key, description, state;

-- 84. Bảng tổng hợp theo Time(Month) + Product + Location(City)
IF OBJECT_ID('dbo.Inventory_3D_Month_Product_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Month_Product_City;
SELECT year, quarter, month, product_key, description, state, city, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Month_Product_City 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, month, product_key, description, state, city;

-- 85. Bảng tổng hợp theo Time(Quarter) + Product + Location(City)
IF OBJECT_ID('dbo.Inventory_3D_Quarter_Product_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Quarter_Product_City;
SELECT year, quarter, product_key, description, state, city, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Quarter_Product_City 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, product_key, description, state, city;

-- 86. Bảng tổng hợp theo Time(Quarter) + Product + Location(State)
IF OBJECT_ID('dbo.Inventory_3D_Quarter_Product_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Quarter_Product_State;
SELECT year, quarter, product_key, description, state, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Quarter_Product_State 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, product_key, description, state;

-- 87. Bảng tổng hợp theo Time(Month) + Product + Location(State)
IF OBJECT_ID('dbo.Inventory_3D_Month_Product_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Month_Product_State;
SELECT year, quarter, month, product_key, description, state, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Month_Product_State 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, month, product_key, description, state;

-- 88. Bảng tổng hợp theo Time(Year) + Store + Location(City)
IF OBJECT_ID('dbo.Inventory_3D_Year_Store_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Year_Store_City;
SELECT year, store_key, phone_number, state, city, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Year_Store_City 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, store_key, phone_number, state, city;

-- 89. Bảng tổng hợp theo Time(Month) + Store + Location(City)
IF OBJECT_ID('dbo.Inventory_3D_Month_Store_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Month_Store_City;
SELECT year, quarter, month, store_key, phone_number, state, city, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Month_Store_City 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, month, store_key, phone_number, state, city;

-- 90. Bảng tổng hợp theo Time(Year) + Store + Location(State)
IF OBJECT_ID('dbo.Inventory_3D_Year_Store_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Year_Store_State;
SELECT year, store_key, phone_number, state, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Year_Store_State 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, store_key, phone_number, state;

-- 91. Bảng tổng hợp theo Time(Quarter) + Store + Location(City)
IF OBJECT_ID('dbo.Inventory_3D_Quarter_Store_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Quarter_Store_City;
SELECT year, quarter, store_key, phone_number, state, city, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Quarter_Store_City 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, store_key, phone_number, state, city;

-- 92. Bảng tổng hợp theo Time(Quarter) + Store + Location(State)
IF OBJECT_ID('dbo.Inventory_3D_Quarter_Store_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Quarter_Store_State;
SELECT year, quarter, store_key, phone_number, state, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Quarter_Store_State 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, store_key, phone_number, state;

-- 93. Bảng tổng hợp theo Time(Month) + Store + Location(State)
IF OBJECT_ID('dbo.Inventory_3D_Month_Store_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Month_Store_State;
SELECT year, quarter, month, store_key, phone_number, state, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Month_Store_State 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, month, store_key, phone_number, state;

-- 94. Bảng tổng hợp theo Product + Store + Location(City)
IF OBJECT_ID('dbo.Inventory_3D_Product_Store_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Product_Store_City;
SELECT product_key, description, store_key, phone_number, state, city, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Product_Store_City 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY product_key, description, store_key, phone_number, state, city;

-- 95. Bảng tổng hợp theo Product + Store + Location(State)
IF OBJECT_ID('dbo.Inventory_3D_Product_Store_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_3D_Product_Store_State;
SELECT product_key, description, store_key, phone_number, state, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_3D_Product_Store_State 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY product_key, description, store_key, phone_number, state;

-- 96. Bảng tổng hợp theo Time(Year) + Product
IF OBJECT_ID('dbo.Inventory_2D_Year_Product', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Year_Product;
SELECT year, product_key, description, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Year_Product 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, product_key, description;

-- 97. Bảng tổng hợp theo Time(Quarter) + Product
IF OBJECT_ID('dbo.Inventory_2D_Quarter_Product', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Quarter_Product;
SELECT year, quarter, product_key, description, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Quarter_Product 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, product_key, description;

-- 98. Bảng tổng hợp theo Time(Month) + Product
IF OBJECT_ID('dbo.Inventory_2D_Month_Product', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Month_Product;
SELECT year, quarter, month, product_key, description, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Month_Product 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, month, product_key, description;

-- 99. Bảng tổng hợp theo Time(Year) + Store
IF OBJECT_ID('dbo.Inventory_2D_Year_Store', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Year_Store;
SELECT year, store_key, phone_number, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Year_Store 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, store_key, phone_number;

-- 100. Bảng tổng hợp theo Time(Quarter) + Store
IF OBJECT_ID('dbo.Inventory_2D_Quarter_Store', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Quarter_Store;
SELECT year, quarter, store_key, phone_number, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Quarter_Store 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, store_key, phone_number;

-- 101. Bảng tổng hợp theo Time(Month) + Store
IF OBJECT_ID('dbo.Inventory_2D_Month_Store', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Month_Store;
SELECT year, quarter, month, store_key, phone_number, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Month_Store 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, month, store_key, phone_number;

-- 102. Bảng tổng hợp theo Time(Year) + Location(City)
IF OBJECT_ID('dbo.Inventory_2D_Year_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Year_City;
SELECT year, state, city, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Year_City 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, state, city;

-- 103. Bảng tổng hợp theo Time(Year) + Location(State)
IF OBJECT_ID('dbo.Inventory_2D_Year_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Year_State;
SELECT year, state, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Year_State 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, state;

-- 104. Bảng tổng hợp theo Time(Month) + Location(City)
IF OBJECT_ID('dbo.Inventory_2D_Month_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Month_City;
SELECT year, quarter, month, state, city, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Month_City 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, month, state, city;

-- 105. Bảng tổng hợp theo Time(Quarter) + Location(City)
IF OBJECT_ID('dbo.Inventory_2D_Quarter_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Quarter_City;
SELECT year, quarter, state, city, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Quarter_City 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, state, city;

-- 106. Bảng tổng hợp theo Time(Quarter) + Location(State)
IF OBJECT_ID('dbo.Inventory_2D_Quarter_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Quarter_State;
SELECT year, quarter, state, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Quarter_State 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, state;

-- 107. Bảng tổng hợp theo Time(Month) + Location(State)
IF OBJECT_ID('dbo.Inventory_2D_Month_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Month_State;
SELECT year, quarter, month, state, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Month_State 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, month, state;

-- 108. Bảng tổng hợp theo Product + Store
IF OBJECT_ID('dbo.Inventory_2D_Product_Store', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Product_Store;
SELECT product_key, description, store_key, phone_number, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Product_Store 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY product_key, description, store_key, phone_number;

-- 109. Bảng tổng hợp theo Product + Location(City)
IF OBJECT_ID('dbo.Inventory_2D_Product_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Product_City;
SELECT product_key, description, state, city, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Product_City 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY product_key, description, state, city;

-- 110. Bảng tổng hợp theo Product + Location(State)
IF OBJECT_ID('dbo.Inventory_2D_Product_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Product_State;
SELECT product_key, description, state, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Product_State 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY product_key, description, state;

-- 111. Bảng tổng hợp theo Store + Location(City)
IF OBJECT_ID('dbo.Inventory_2D_Store_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Store_City;
SELECT store_key, phone_number, state, city, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Store_City 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY store_key, phone_number, state, city;

-- 112. Bảng tổng hợp theo Store + Location(State)
IF OBJECT_ID('dbo.Inventory_2D_Store_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_2D_Store_State;
SELECT store_key, phone_number, state, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_2D_Store_State 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY store_key, phone_number, state;

-- 113. Bảng tổng hợp theo Time(Year)
IF OBJECT_ID('dbo.Inventory_1D_Year', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_1D_Year;
SELECT year, SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_1D_Year 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year;

-- 114. Bảng tổng hợp theo Time(Quarter)
IF OBJECT_ID('dbo.Inventory_1D_Quarter', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_1D_Quarter;
SELECT year, quarter, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_1D_Quarter 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter;

-- 115. Bảng tổng hợp theo Time(Month)
IF OBJECT_ID('dbo.Inventory_1D_Month', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_1D_Month;
SELECT year, quarter, month, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_1D_Month 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY year, quarter, month;

-- 116. Bảng tổng hợp theo Product
IF OBJECT_ID('dbo.Inventory_1D_Product', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_1D_Product;
SELECT product_key, description, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_1D_Product 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY product_key, description;

-- 117. Bảng tổng hợp theo Store
IF OBJECT_ID('dbo.Inventory_1D_Store', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_1D_Store;
SELECT store_key, phone_number, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_1D_Store 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY store_key, phone_number;

-- 118. Bảng tổng hợp theo Location(State)
IF OBJECT_ID('dbo.Inventory_1D_State', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_1D_State;
SELECT state, SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_1D_State 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY state;

-- 119. Bảng tổng hợp theo Location(City)
IF OBJECT_ID('dbo.Inventory_1D_City', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_1D_City;
SELECT state, city, 
    SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_1D_City 
FROM dbo.Inventory_4D_Month_Product_Store_City 
GROUP BY state, city;

-- 120. Bảng tổng hợp tất cả (Apex Cuboid)
IF OBJECT_ID('dbo.Inventory_0D_All', 'U') IS NOT NULL 
    DROP TABLE dbo.Inventory_0D_All;
SELECT SUM(import_quantity) AS import_quantity, SUM(export_quantity) AS export_quantity
INTO dbo.Inventory_0D_All 
FROM dbo.Inventory_4D_Month_Product_Store_City;

/*
================================================================================
                    HƯỚNG DẪN SỬ DỤNG CÁC KHỐI DỮ LIỆU OLAP
================================================================================

1. CẤU TRÚC ĐẶT TÊN KHỐI DỮ LIỆU:
   Tên bảng: [Loại_Số_Chiều]_[Chiều1]_[Chiều2]_[Chiều3]_[Chiều4]
   
   Ví dụ: Sales_4D_Month_Product_CustomerKey_City
   - Sales: Loại dữ liệu (Sales hoặc Inventory)
   - 4D: Số chiều (4, 3, 2, 1, hoặc 0)
   - Month: Cấp độ thời gian (Year, Quarter, Month)
   - Product: Sản phẩm
   - CustomerKey: Khách hàng cụ thể (Key) hoặc loại (Type)
   - City: Vị trí (City hoặc State)

2. CÁC KHỐI SALES CHÍNH (72 bảng):
   ┌─ BẢNG 1-4: 4D CHI TIẾT - Time(Tháng) + Sản phẩm + Khách(ID+Loại) + Vị trí
   │   Dùng cho: Drill down phân tích tường tận, báo cáo chi tiết
   │   VD: Tháng 5, sản phẩm A, khách hàng ID 123 (Du lịch), thành phố HN bán được 500k
   │   Bảng cơ sở: Sales_4D_Month_Product_CustomerKey_City
   │
   ├─ BẢNG 5-12: 4D CHI TIẾT (QUÝ/NĂM) - Tổng hợp theo quý hoặc năm
   │   Dùng cho: So sánh hiệu suất theo kỳ báo cáo
   │
   ├─ BẢNG 13-40: 3D TỔNG HỢP - Loại bỏ 1 chiều
   │   Dùng cho: ROLL UP - tổng hợp bỏ qua một yếu tố
   │   Ví dụ:
   │   - Bảng 13: Year + Product + CustomerType (không xem từng khách) 
   │     → So sánh: Khách du lịch vs bưu điện mua sản phẩm nào nhiều nhất năm ngoái?
   │   - Bảng 19: Year + Product + City
   │     → Hỏi: Sản phẩm nào bán chạy nhất ở từng thành phố?
   │   - Bảng 25: Year + CustomerType + City
   │     → Hỏi: Thành phố nào có khách du lịch nhiều nhất?
   │
   ├─ BẢNG 41-63: 2D BẢNG CHÉO - Chỉ 2 chiều
   │   Dùng cho: Tạo biểu đồ, bảng so sánh 2 yếu tố
   │   Ví dụ:
   │   - Bảng 41: Time(Year) + Product
   │     → Doanh số từng sản phẩm qua các năm (biểu đồ cột/đường)
   │   - Bảng 51: Time(Year) + Location(State)
   │     → Doanh số từng bang qua các năm
   │   - Bảng 56: Product + CustomerType
   │     → So sánh: Sản phẩm nào bán cho khách du lịch, bưu điện?
   │
   ├─ BẢNG 64-71: 1D TỔNG QUÁT - Chỉ 1 chiều
   │   Dùng cho: Nhìn tổng quát từ một góc độ
   │   Ví dụ:
   │   - Bảng 64: Year → Tổng doanh số năm nào cao nhất?
   │   - Bảng 67: Product → Sản phẩm nào bán tốt nhất?
   │   - Bảng 71: City → Thành phố nào có doanh số cao nhất?
   │
   └─ BẢNG 72: 0D TỔNG THỂ (Apex Cuboid)
       Chỉ là 1 con số duy nhất: Tổng doanh số toàn công ty

3. CÁC KHỐI INVENTORY CHÍNH (48 bảng):
   Cấu trúc tương tự như Sales nhưng focus vào NHẬP/XUẤT KHO
   - BẢNG 73-78: 4D chi tiết - Time + Product + Store + Location
   - BẢNG 79-95: 3D tổng hợp
   - BẢNG 96-112: 2D bảng chéo
   - BẢNG 113-119: 1D tổng quát
   - BẢNG 120: 0D tổng thể
   
   Từ: dbo.Inventory_4D_Month_Product_Store_City
   - Time: Year, Quarter, Month
   - Product: Mã & mô tả sản phẩm
   - Store: Cửa hàng & số điện thoại
   - Location: Bang (State) & Thành phố (City)
   - Độ đo: import_quantity (nhập), export_quantity (xuất)

4. CÁC PHÉP TOÁN OLAP THƯỜNG DÙNG:

   A. DRILL DOWN (Khoan sâu vào chi tiết):
      Year → Quarter → Month
      State → City
      CustomerType → CustomerKey
      
      Ví dụ: Năm 2024 bán 1 tỷ đ, khoan sâu xem quý nào bán nhiều nhất
      Sử dụng: Year (Bảng 1D) → Quarter (Bảng 2D) → Month (Bảng 3D) → Day (Bảng 4D)

   B. ROLL UP (Cuộn lên thành tổng hợp):
      Month → Quarter → Year
      City → State  
      CustomerKey → CustomerType
      
      Ví dụ: Chi tiết từng tháng, cuộn lên thành quý để so sánh
      Sử dụng: Bảng 4D (Month) → Bảng 3D (Quarter) → Bảng 2D (Year)

   C. SLICE (Cắt lát - lọc theo 1 chiều):
      Giữ nguyên các chiều khác, chỉ lọc 1 chiều
      
      Ví dụ: Chỉ xem doanh số sản phẩm A (lọc theo Product)
      Sử dụng: WHERE product_key = 'A' trên bảng phù hợp

   D. DICE (Chia miếng - lọc theo nhiều chiều):
      Lọc theo 2 hoặc nhiều chiều cùng lúc
      
      Ví dụ: Xem doanh số sản phẩm A & B, ở năm 2024, bang California
      Sử dụng: WHERE product_key IN ('A','B') AND year = 2024 AND state = 'CA'

   E. PIVOT (Xoay - đổi vị trí chiều):
      Thay đổi vị trí các chiều trên bảng chéo
      
      Ví dụ: Thay vì hàng = Sản phẩm, Cột = Năm
              Sang hàng = Năm, Cột = Sản phẩm
      Sử dụng: Lấy dữ liệu từ Sales_2D_Year_Product, dùng PIVOT trong SQL

5. NHÓM CÂU TRUY VẤN VÀ KHỐI PHÙ HỢP:

   📊 "Doanh số tháng này như thế nào?"
   → Dùng: Sales_2D_Month_Product (năm/quý/tháng + sản phẩm)
   → Lọc: WHERE month = 5 AND year = 2024
   → Kết quả: Từng sản phẩm bán được bao nhiêu tháng 5

   📊 "Khách du lịch vs bưu điện, ai mua nhiều hơn?"
   → Dùng: Sales_1D_CustomerType (chỉ loại khách)
   → Or: Sales_2D_Year_CustomerType, Sales_2D_Product_CustomerType
   → Kết quả: So sánh doanh số giữa 2 loại khách

   📊 "Bang California bán được bao nhiêu trong năm 2024?"
   → Dùng: Sales_2D_Year_State hoặc Sales_3D_Year_Product_State
   → Lọc: WHERE state = 'CA' AND year = 2024
   → Kết quả: Tổng or chi tiết theo sản phẩm

   📊 "Tồn kho cửa hàng #5 hiện ra sao?"
   → Dùng: Inventory_1D_Store hoặc Inventory_2D_Month_Store
   → Lọc: WHERE store_key = 5
   → Kết quả: Tổng nhập/xuất của cửa hàng

   📊 "Sản phẩm nào bán ít nhất mỗi quý?"
   → Dùng: Inventory_3D_Quarter_Product_Store hoặc Sales_2D_Quarter_Product
   → Sắp xếp: ORDER BY quantity_sold ASC
   → Kết quả: Hàng top bán chậm

6. CÁCH CHỌN KHỐI DỮ LIỆU:
   - Cần chi tiết đủ về khách: Dùng 4D (với CustomerKey)
   - Chỉ cần loại khách: Dùng 3D-4D (với CustomerType)
   - Cần so sánh 2 yếu tố: Dùng 2D
   - Cần nhìn tổng quát: Dùng 1D
   - Chỉ cần 1 con số: Dùng 0D (Apex Cuboid)

7. HIỆU SUẤT CÁC KHỐI:
   - Khối 4D → 3D → 2D → 1D → 0D: Nhanh hơn (dữ liệu ít hơn)
   - Ưu tiên dùng khối nhỏ nhất (ít chiều) nếu không cần chi tiết
   - Nếu cần kết hợp nhiều chiều, có thể JOINvới khối 3D

================================================================================
                              KẾT LUẬN
================================================================================
Các khối dữ liệu này tạo thành một "lập phương dữ liệu" (Data Cube) cho phép:
- Phân tích từ mọi góc độ (Sales: từng khách, sản phẩm, địa điểm, thời gian)
- Tổng hợp/chi tiết dữ liệu nhanh chóng (không cần tính toán lại)
- Hỗ trợ các báo cáo OLAP: Drill down, Roll up, Slice, Dice, Pivot

Người phát triển/BI Analyst sẽ chọn khối thích hợp tùy theo yêu cầu báo cáo.

================================================================================
*/