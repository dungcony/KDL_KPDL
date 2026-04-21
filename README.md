# Data Warehouse & OLAP System Documentation

## 📋 Tổng Quan

Hệ thống Data Warehouse & OLAP được thiết kế để phân tích dữ liệu về:

- **Bán hàng (Sales)** - Phân tích doanh thu, lượng bán theo nhiều chiều
- **Tồn kho (Inventory)** - Quản lý nhập/xuất kho theo cửa hàng và sản phẩm

---

## 🗂️ Cấu Trúc Database

### Kiến Trúc Star Schema

```
                    dim_time
                      ↑
                      |
dim_product → fact_sales ← dim_customer → dim_location
                      ↑
                      |
                  (fact_inventory + dim_store)
```

---

## 📊 Bảng Chiều (Dimensions)

### 1. **dim_time** - Bảng Chiều Thời Gian

Lưu trữ thông tin về thời gian, hỗ trợ phân tích theo năm, quý, tháng

| Cột | Kiểu Dữ Liệu | Mô Tả |
|-----|-------------|-------|
| `time_key` | INT | Khóa chính (định danh duy nhất) - Định dạng YYYYMM |
| `year` | INT | Năm (vd: 2024) |
| `quarter` | INT | Quý (1-4) |
| `month` | INT | Tháng (1-12) |
| `created_at` | DATETIME2 | Ngày tạo bản ghi |

**Ví dụ dữ liệu:**

```
time_key | year | quarter | month
---------|------|---------|-------
202401   | 2024 |    1    |   1
202402   | 2024 |    1    |   2
202403   | 2024 |    1    |   3
```

---

### 2. **dim_product** - Bảng Chiều Sản Phẩm

Danh sách các sản phẩm được bán

| Cột | Kiểu Dữ Liệu | Mô Tả |
|-----|-------------|-------|
| `product_key` | INT | Khóa chính - Định danh sản phẩm |
| `description` | VARCHAR(MAX) | Tên/Mô tả sản phẩm |
| `size` | VARCHAR(100) | Kích cỡ (S, M, L, XL, Free, ...) |
| `weight` | FLOAT | Trọng lượng (kg) |
| `created_at` | DATETIME2 | Ngày tạo bản ghi |

**Ví dụ dữ liệu:**

```
product_key | description      | size  | weight
------------|------------------|-------|--------
1           | Áo phông cotton  | M     | 0.2
2           | Quần jean        | L     | 0.6
4           | Giày thể thao    | 42    | 0.4
```

---

### 3. **dim_location** - Bảng Chiều Vị Trí

Thông tin địa lý: bang/tỉnh và thành phố

| Cột | Kiểu Dữ Liệu | Mô Tả |
|-----|-------------|-------|
| `location_key` | INT | Khóa chính - Định danh vị trí |
| `state` | VARCHAR(100) | Tên bang/tỉnh (Hà Nội, TP.HCM, ...) |
| `city` | VARCHAR(100) | Tên thành phố/quận |
| `created_at` | DATETIME2 | Ngày tạo bản ghi |

**Ví dụ dữ liệu:**

```
location_key | state        | city
------------|--------------|----------
1           | Hà Nội       | Hoàn Kiếm
2           | Hà Nội       | Ba Đình
3           | Hồ Chí Minh  | Quận 1
```

---

### 4. **dim_customer** - Bảng Chiều Khách Hàng

Thông tin khách hàng và loại khách

| Cột | Kiểu Dữ Liệu | Mô Tả |
|-----|-------------|-------|
| `customer_key` | INT | Khóa chính - Định danh khách hàng |
| `customer_name` | VARCHAR(MAX) | Tên khách hàng |
| `customer_type` | VARCHAR(50) | Loại khách: `tourist` (Du lịch), `postal` (Bưu điện), `tourist_postal` (Cả hai) |
| `location_key` | INT | 🔗 Liên kết đến `dim_location` |
| `created_at` | DATETIME2 | Ngày tạo bản ghi |

**Ví dụ dữ liệu:**

```
customer_key | customer_name | customer_type | location_key
-------------|---------------|---------------|-------------
1            | Nguyễn Văn A  | tourist       | 1
2            | Trần Thị B    | postal        | 2
3            | Phạm Văn C    | tourist_postal| 3
```

---

### 5. **dim_store** - Bảng Chiều Cửa Hàng

Thông tin cửa hàng của doanh nghiệp

| Cột | Kiểu Dữ Liệu | Mô Tả |
|-----|-------------|-------|
| `store_key` | INT | Khóa chính - Định danh cửa hàng |
| `location_key` | INT | 🔗 Liên kết đến `dim_location` |
| `phone_number` | VARCHAR(20) | Số điện thoại cửa hàng |
| `created_at` | DATETIME | Ngày tạo bản ghi |

**Ví dụ dữ liệu:**

```
store_key | location_key | phone_number
----------|--------------|---------------
1         | 1            | 024-1234567
2         | 2            | 024-2345678
3         | 3            | 028-3456789
```

---

## 📈 Bảng Sự Kiện (Facts)

### 1. **fact_sales** - Bảng Sự Kiện Bán Hàng

Ghi lại mọi giao dịch bán hàng

| Cột | Kiểu Dữ Liệu | Mục Đích |
|-----|-------------|---------|
| `sales_key` | INT | Khóa chính - Định danh giao dịch (PK, AUTO-INCREMENT) |
| `time_key` | INT | 🔗 **Chiều thời gian** - Khi nào bán hàng? (FK → `dim_time.time_key`) |
| `product_key` | INT | 🔗 **Chiều sản phẩm** - Sản phẩm nào được bán? (FK → `dim_product.product_key`) |
| `customer_key` | INT | 🔗 **Chiều khách hàng** - Bán cho ai? (FK → `dim_customer.customer_key`) |
| `quantity_sold` | INT | 📊 **Số lượng bán** - Bao nhiêu cái/chiếc được bán |
| `revenue` | FLOAT | 💰 **Doanh thu** - Tổng tiền bán (VND) |
| `created_at` | DATETIME | Ngày ghi nhận giao dịch |

**Công dụng các thuộc tính:**

- `quantity_sold` - Phân tích xu hướng bán hàng, so sánh sản phẩm
- `revenue` - Tính doanh thu tổng, doanh thu theo sản phẩm, khách hàng, vị trí

**Ví dụ dữ liệu:**

```
sales_key | time_key | product_key | customer_key | quantity_sold | revenue
----------|----------|-------------|--------------|---------------|----------
1         | 202401   | 1           | 1            | 5             | 250000
2         | 202401   | 2           | 2            | 3             | 600000
3         | 202402   | 1           | 3            | 7             | 140000
```

**Mối Quan Hệ:**

```
fact_sales
├── time_key → dim_time (Khi nào bán?)
├── product_key → dim_product (Bán cái gì?)
├── customer_key → dim_customer (Bán cho ai?)
│                  └── location_key → dim_location (Bán ở đâu?)
└── Metrics: quantity_sold, revenue
```

---

### 2. **fact_inventory** - Bảng Sự Kiện Tồn Kho

Ghi lại các sự kiện nhập/xuất kho

| Cột | Kiểu Dữ Liệu | Mục Đích |
|-----|-------------|---------|
| `inventory_key` | INT | Khóa chính - Định danh sự kiện kho (PK, AUTO-INCREMENT) |
| `time_key` | INT | 🔗 **Chiều thời gian** - Khi nào? (FK → `dim_time.time_key`) |
| `product_key` | INT | 🔗 **Chiều sản phẩm** - Sản phẩm nào? (FK → `dim_product.product_key`) |
| `store_key` | INT | 🔗 **Chiều cửa hàng** - Cửa hàng nào? (FK → `dim_store.store_key`) |
| `import_quantity` | INT | 📥 **Lượng nhập** - Số lượng hàng nhập kho |
| `export_quantity` | INT | 📤 **Lượng xuất** - Số lượng hàng xuất kho (bán) |
| `created_at` | DATETIME | Ngày ghi nhận sự kiện |

**Công dụng các thuộc tính:**

- `import_quantity` - Theo dõi nhập kho, lập kế hoạch mua hàng
- `export_quantity` - Theo dõi bán hàng, đánh giá tốc độ tiêu thụ

**Ví dụ dữ liệu:**

```
inventory_key | time_key | product_key | store_key | import_quantity | export_quantity
--------------|----------|-------------|-----------|-----------------|----------------
1             | 202401   | 1           | 1         | 100             | 50
2             | 202401   | 2           | 2         | 80              | 25
3             | 202402   | 1           | 3         | 150             | 70
```

**Mối Quan Hệ:**

```
fact_inventory
├── time_key → dim_time (Khi nào?)
├── product_key → dim_product (Sản phẩm nào?)
├── store_key → dim_store (Cửa hàng nào?)
│             └── location_key → dim_location (Ở đâu?)
└── Metrics: import_quantity, export_quantity
```

---

## 🔗 Mối Quan Hệ Chi Tiết

### Biểu Đồ ER (Entity-Relationship)

```
┌─────────────────┐
│    dim_time     │
│─────────────────│
│ time_key (PK)   │
│ year            │
│ quarter         │
│ month           │
└────────┬────────┘
         │
         ├──────────────────────────────────┐
         │                                  │
         │ (FK: time_key)           (FK: time_key)
         │                                  │
    ┌────┴────────┐              ┌────────┴──┐
    │ fact_sales  │              │fact_inventory
    ├─────────────┤              ├──────────────┤
    │sales_key(PK)│              │inventory_key │
    │time_key(FK) │              │time_key(FK)  │
    │product_key  │              │product_key   │
    │customer_key │              │store_key(FK) │
    │quantity_sold│              │import_qty    │
    │revenue      │              │export_qty    │
    └────┬─┬──┬───┘              └──────┬───────┘
         │ │  │                         │
   (FK) │ │  │                    (FK) │
       │ │  │                         │
       │ │  ├────────────────────────┐ │
       │ │  │                        │ │
       │ │  ├──────────────────┐     │ │
       │ │  │                 │     │ │
   ┌───┘ │  │          ┌──────┴──┐  │ │
   │     │  │          │dim_store│  │ │
   │     │  │          ├─────────┤  │ │
   │     │  │          │store_key│  │ │
   │     │  │          │location │◄──┘
   │     │  │          │_key(FK) │
   │     │  │          └────┬────┘
   │     │  │               │
   │     │  │          (FK) │
   │     │  │               │
   │     │  ├──────────────────────────┐
   │     │  │                          │
   │     │  │                    ┌─────┴─────────┐
   │     │  │                    │ dim_location  │
   │     │  │                    ├───────────────┤
   │     │  │                    │location_key   │
   │     │  │                    │state          │
   │     │  │                    │city           │
   │     │  │                    └─────────────┬─┘
   │     │  │                          (FK)    │
   │     │  │                                  │
   │     │  │                                  │
   │     │  ├──────────────────────────────────┤
   │     │  │                                  │
   │ ┌───┴──┴──┐                               │
   │ │dim_prod │                               │
   │ │uct      │                               │
   │ ├─────────┤                               │
   │ │product_ │                               │
   │ │key (PK) │                               │
   │ │descrip- │                               │
   │ │tion     │                               │
   │ │size     │                               │
   │ │weight   │                               │
   │ └────┬────┘                               │
   │      │                                    │
   │  (FK)│                                    │
   │      │                                    │
   │ ┌────┴──────────────┐                    │
   │ │ dim_customer      │                    │
   │ ├───────────────────┤                    │
   │ │ customer_key (PK) │                    │
   │ │ customer_name     │                    │
   │ │ customer_type     │                    │
   │ │ location_key (FK) ├────────────────────┘
   │ └───────────────────┘
   │
   └────────────────────────┐
                            │
                       (FK) │
                            ▼
                    ┌─────────────┐
                    │ dim_product │
                    │ (Product)   │
                    └─────────────┘
```

---

## 💾 Bảng OLAP (Data Cubes)

Ngoài bảng Dimension và Fact, hệ thống có **120+ bảng OLAP** được tạo từ các dữ liệu của fact_sales và fact_inventory.

### Phân Loại Bảng OLAP

#### **Sales Cubes**

- `Sales_0D_All` - Tổng hợp toàn bộ
- `Sales_1D_*` - Theo 1 chiều (Year, Quarter, Month, Product, CustomerType, State, City)
- `Sales_2D_*` - Theo 2 chiều (Time+Product, Time+Customer, Time+Location, Product+Customer, ...)
- `Sales_3D_*` - Theo 3 chiều (Time+Product+Customer, Time+Product+Location, ...)
- `Sales_4D_*` - Theo 4 chiều (Month+Product+CustomerKey+City, ...)

#### **Inventory Cubes**

- `Inventory_0D_All` - Tổng hợp toàn bộ
- `Inventory_1D_*` - Theo 1 chiều (Year, Quarter, Month, Product, Store, State, City)
- `Inventory_2D_*` - Theo 2 chiều
- `Inventory_3D_*` - Theo 3 chiều
- `Inventory_4D_*` - Theo 4 chiều

---

## 🛠️ Công Cụ & Cách Sử Dụng

### 1. Chạy Ứng Dụng

```bash
python main.py
```

### 2. Menu Chính

```
============================================================
  DATA WAREHOUSE & OLAP MANAGEMENT SYSTEM
============================================================

[MAIN MENU] Chọn service:
  [1] Data Warehouse (DW)          - Khởi tạo bảng Dim/Fact
  [2] OLAP Cubes                   - Khởi tạo 120+ bảng OLAP
  [3] Data View                    - Xem dữ liệu từ các bảng
  [0] Thoát
```

### 3. Data View Service

#### Xem tất cả bảng (Gồm DW, OLAP, Dimensions, Facts)

- Chọn [3] Data View
- Chọn [2] Xem dữ liệu từ các bảng OLAP Cubes
- Chọn bảng muốn xem
- Nhập số bản ghi cần hiển thị

#### Ví dụ Truy Vấn

```sql
-- Doanh thu theo năm
SELECT * FROM dbo.Sales_1D_Year

-- Doanh thu theo sản phẩm
SELECT * FROM dbo.Sales_1D_Product

-- Tồn kho theo cửa hàng
SELECT * FROM dbo.Inventory_3D_Year_Product_Store

-- Tổng doanh thu toàn bộ
SELECT * FROM dbo.Sales_0D_All
```

---

## 📊 Các Phân Tích Thường Dùng

### 1. **Phân Tích Doanh Thu**

```sql
-- Doanh thu theo năm
SELECT year, SUM(revenue) FROM dbo.Sales_1D_Year GROUP BY year

-- Doanh thu theo sản phẩm
SELECT description, SUM(revenue) FROM dbo.Sales_1D_Product GROUP BY description

-- Doanh thu theo loại khách hàng
SELECT customer_type, SUM(revenue) FROM dbo.Sales_1D_CustomerType GROUP BY customer_type

-- Doanh thu theo vị trí
SELECT state, city, SUM(revenue) FROM dbo.Sales_1D_City GROUP BY state, city
```

### 2. **Phân Tích Tồn Kho**

```sql
-- Tồn kho theo cửa hàng
SELECT store_key, SUM(import_quantity) - SUM(export_quantity) AS inventory 
FROM dbo.fact_inventory GROUP BY store_key

-- Sản phẩm bán chạy nhất
SELECT product_key, SUM(export_quantity) FROM dbo.fact_inventory GROUP BY product_key

-- Cửa hàng nhập kho nhiều nhất
SELECT store_key, SUM(import_quantity) FROM dbo.fact_inventory GROUP BY store_key
```

### 3. **So Sánh Giữa Các Chiều**

```sql
-- So sánh doanh thu: Du lịch vs Bưu điện
SELECT customer_type, SUM(revenue) FROM dbo.Sales_1D_CustomerType GROUP BY customer_type

-- So sánh doanh thu theo quý
SELECT year, quarter, SUM(revenue) FROM dbo.Sales_1D_Quarter GROUP BY year, quarter

-- So sánh bán hàng theo sản phẩm và loại khách
SELECT product_key, customer_type, SUM(revenue) 
FROM dbo.Sales_2D_Product_CustomerType 
GROUP BY product_key, customer_type
```

---

## 🗄️ Cấu Trúc Thư Mục

```
KDL_KPDL/
├── DW/                          # Data Warehouse
│   ├── databases/
│   │   ├── __init__.py
│   │   ├── base.py             # Base class cho tất cả bảng
│   │   └── connect.py          # Hàm kết nối database
│   ├── dims/                    # Bảng Dimension
│   │   ├── dim_time.py
│   │   ├── dim_product.py
│   │   ├── dim_location.py
│   │   ├── dim_customer.py
│   │   └── dim_store.py
│   ├── facts/                   # Bảng Sự Kiện
│   │   ├── fact_sales.py
│   │   └── fact_inventory.py
│   ├── services/
│   │   ├── base_service.py      # Base service
│   │   ├── create_dw_service.py # Khởi tạo DW
│   │   ├── create_olap-service.py # Khởi tạo OLAP
│   │   └── data_view_service.py # Xem dữ liệu
│   ├── config.py
│   ├── main.py                  # Main menu
│   └── docker-compose.yml
├── OLAP/                        # SQL Scripts cho OLAP
│   ├── sales_data_cubes/        # 120+ bảng Sales
│   │   ├── Base.sql
│   │   ├── 0D.sql
│   │   ├── 1D.sql
│   │   ├── 2D.sql
│   │   ├── 3D.sql
│   │   └── 4D.sql
│   └── inventories_data_cubes/  # 120+ bảng Inventory
│       ├── Base.sql
│       ├── 0D.sql
│       ├── 1D.sql
│       ├── 2D.sql
│       ├── 3D.sql
│       └── 4D.sql
└── docs/
    └── SQLQueryOLAP.sql
```

---

## 🔑 Khóa Chính (Primary Key) và Khóa Ngoài (Foreign Key)

| Bảng | PK | FK |
|------|----|----|
| `dim_time` | `time_key` | - |
| `dim_product` | `product_key` | - |
| `dim_location` | `location_key` | - |
| `dim_customer` | `customer_key` | `location_key` → `dim_location` |
| `dim_store` | `store_key` | `location_key` → `dim_location` |
| `fact_sales` | `sales_key` | `time_key`, `product_key`, `customer_key` |
| `fact_inventory` | `inventory_key` | `time_key`, `product_key`, `store_key` |

---

## 📝 Quy Ước Đặt Tên

| Loại | Quy Ước | Ví Dụ |
|------|--------|-------|
| Bảng Dimension | `dim_*` | `dim_time`, `dim_product` |
| Bảng Fact | `fact_*` | `fact_sales`, `fact_inventory` |
| Bảng OLAP | `{Loại}_{NLevel}_*` | `Sales_1D_Year`, `Inventory_4D_Month_Product_Store_City` |
| Khóa | `{bảng}_key` | `time_key`, `product_key` |
| Chỉ Mục | `idx_{bảng}_{cột}` | `idx_dim_customer_location` |

---

## 🚀 Lựa Chọn Tiếp Theo

1. **Khởi tạo Data Warehouse** → Tạo bảng Dimension và Fact
2. **Khởi tạo OLAP Cubes** → Tạo 120+ bảng phân tích
3. **Xem dữ liệu** → Khám phá dữ liệu từ bất kỳ bảng nào

---

## 📞 Hỗ Trợ

- Database: SQL Server
- ORM: pyodbc
- Python: 3.9+

Chúc bạn phân tích dữ liệu vui vẻ! 🎉
