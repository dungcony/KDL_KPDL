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