"""
Data Warehouse Initialization Script
Khởi tạo Data Warehouse với các bảng Dimension và Fact
"""

import sqlite3
from typing import List, Tuple
from datetime import datetime


class DataWarehouseInitializer:
    """
    Khởi tạo Data Warehouse với schema cho các bảng Dimension và Fact
    """
    
    def __init__(self, db_path: str = "datawarehouse.db"):
        """
        Khởi tạo kết nối tới database
        
        Args:
            db_path: Đường dẫn tới file database SQLite
        """
        self.db_path = db_path
        self.conn = None
        self.cursor = None
    
    def connect(self):
        """Kết nối tới database"""
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        print(f"✓ Kết nối tới database: {self.db_path}")
    
    def disconnect(self):
        """Ngắt kết nối database"""
        if self.conn:
            self.conn.close()
            print("✓ Ngắt kết nối database")
    
    def execute_query(self, query: str, params: Tuple = None):
        """
        Thực thi một câu lệnh SQL
        
        Args:
            query: Câu lệnh SQL
            params: Tham số cho câu lệnh SQL
        """
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"✗ Lỗi khi thực thi câu lệnh: {e}")
            self.conn.rollback()
    
    def create_dimension_tables(self):
        """Tạo tất cả các bảng Dimension"""
        print("\n=== Tạo các bảng Dimension ===\n")
        
        # 1. Bảng dim_time (Chiều thời gian)
        print("Tạo bảng dim_time...")
        self.execute_query("""
            CREATE TABLE IF NOT EXISTS dim_time (
                time_key INTEGER PRIMARY KEY,
                year INTEGER NOT NULL,
                quarter INTEGER NOT NULL,
                month INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(year, quarter, month)
            )
        """)
        print("✓ Bảng dim_time đã tạo")
        
        # 2. Bảng dim_product (Chiều sản phẩm)
        print("Tạo bảng dim_product...")
        self.execute_query("""
            CREATE TABLE IF NOT EXISTS dim_product (
                product_key INTEGER PRIMARY KEY,
                description TEXT NOT NULL,
                size TEXT,
                weight REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✓ Bảng dim_product đã tạo")
        
        # 3. Bảng dim_location (Chiều địa điểm)
        print("Tạo bảng dim_location...")
        self.execute_query("""
            CREATE TABLE IF NOT EXISTS dim_location (
                location_key INTEGER PRIMARY KEY,
                state TEXT NOT NULL,
                city TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(state, city)
            )
        """)
        print("✓ Bảng dim_location đã tạo")
        
        # 4. Bảng dim_customer (Chiều khách hàng)
        print("Tạo bảng dim_customer...")
        self.execute_query("""
            CREATE TABLE IF NOT EXISTS dim_customer (
                customer_key INTEGER PRIMARY KEY,
                customer_name TEXT NOT NULL,
                customer_type TEXT NOT NULL CHECK (customer_type IN ('tourist', 'postal', 'tourist_postal')),
                location_key INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (location_key) REFERENCES dim_location(location_key)
            )
        """)
        print("✓ Bảng dim_customer đã tạo")
        
        # 5. Bảng dim_store (Chiều cửa hàng)
        print("Tạo bảng dim_store...")
        self.execute_query("""
            CREATE TABLE IF NOT EXISTS dim_store (
                store_key INTEGER PRIMARY KEY,
                location_key INTEGER NOT NULL,
                phone_number TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (location_key) REFERENCES dim_location(location_key)
            )
        """)
        print("✓ Bảng dim_store đã tạo")
    
    def create_fact_tables(self):
        """Tạo tất cả các bảng Fact"""
        print("\n=== Tạo các bảng Fact ===\n")
        
        # 1. Bảng fact_sales (Bảng sự kiện bán hàng)
        print("Tạo bảng fact_sales...")
        self.execute_query("""
            CREATE TABLE IF NOT EXISTS fact_sales (
                sales_key INTEGER PRIMARY KEY AUTOINCREMENT,
                time_key INTEGER NOT NULL,
                product_key INTEGER NOT NULL,
                customer_key INTEGER NOT NULL,
                quantity_sold INTEGER NOT NULL,
                revenue REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (time_key) REFERENCES dim_time(time_key),
                FOREIGN KEY (product_key) REFERENCES dim_product(product_key),
                FOREIGN KEY (customer_key) REFERENCES dim_customer(customer_key)
            )
        """)
        print("✓ Bảng fact_sales đã tạo")
        
        # 2. Bảng fact_inventory (Bảng sự kiện kho)
        print("Tạo bảng fact_inventory...")
        self.execute_query("""
            CREATE TABLE IF NOT EXISTS fact_inventory (
                inventory_key INTEGER PRIMARY KEY AUTOINCREMENT,
                time_key INTEGER NOT NULL,
                product_key INTEGER NOT NULL,
                store_key INTEGER NOT NULL,
                import_quantity INTEGER NOT NULL DEFAULT 0,
                export_quantity INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (time_key) REFERENCES dim_time(time_key),
                FOREIGN KEY (product_key) REFERENCES dim_product(product_key),
                FOREIGN KEY (store_key) REFERENCES dim_store(store_key)
            )
        """)
        print("✓ Bảng fact_inventory đã tạo")
    
    def insert_sample_data(self):
        """Chèn dữ liệu mẫu vào các bảng"""
        print("\n=== Chèn dữ liệu mẫu ===\n")
        
        # 1. Dữ liệu cho dim_time
        print("Chèn dữ liệu dim_time...")
        time_data = [
            (202401, 2024, 1, 1),
            (202402, 2024, 1, 2),
            (202403, 2024, 1, 3),
            (202404, 2024, 2, 1),
            (202405, 2024, 2, 2),
            (202406, 2024, 2, 3),
            (202407, 2024, 3, 1),
            (202408, 2024, 3, 2),
            (202409, 2024, 3, 3),
        ]
        for time_key, year, quarter, month in time_data:
            self.execute_query(
                "INSERT OR IGNORE INTO dim_time (time_key, year, quarter, month) VALUES (?, ?, ?, ?)",
                (time_key, year, quarter, month)
            )
        print(f"✓ Đã chèn {len(time_data)} bản ghi vào dim_time")
        
        # 2. Dữ liệu cho dim_location
        print("Chèn dữ liệu dim_location...")
        location_data = [
            (1, "Hà Nội", "Hoàn Kiếm"),
            (2, "Hà Nội", "Ba Đình"),
            (3, "Hồ Chí Minh", "Quận 1"),
            (4, "Hồ Chí Minh", "Quận 3"),
            (5, "Đà Nẵng", "Hải Châu"),
        ]
        for location_key, state, city in location_data:
            self.execute_query(
                "INSERT OR IGNORE INTO dim_location (location_key, state, city) VALUES (?, ?, ?)",
                (location_key, state, city)
            )
        print(f"✓ Đã chèn {len(location_data)} bản ghi vào dim_location")
        
        # 3. Dữ liệu cho dim_product
        print("Chèn dữ liệu dim_product...")
        product_data = [
            (1, "Áo phông cotton", "M", 0.2),
            (2, "Quần jean", "L", 0.6),
            (3, "Căp sơn", "Free", 0.1),
            (4, "Giày thể thao", "42", 0.4),
            (5, "Tất lửng", "Free", 0.05),
        ]
        for product_key, description, size, weight in product_data:
            self.execute_query(
                "INSERT OR IGNORE INTO dim_product (product_key, description, size, weight) VALUES (?, ?, ?, ?)",
                (product_key, description, size, weight)
            )
        print(f"✓ Đã chèn {len(product_data)} bản ghi vào dim_product")
        
        # 4. Dữ liệu cho dim_customer
        print("Chèn dữ liệu dim_customer...")
        customer_data = [
            (1, "Nguyễn Văn A", "tourist", 1),
            (2, "Trần Thị B", "postal", 2),
            (3, "Phạm Văn C", "tourist_postal", 3),
            (4, "Hoàng Thị D", "tourist", 4),
            (5, "Võ Văn E", "postal", 5),
        ]
        for customer_key, customer_name, customer_type, location_key in customer_data:
            self.execute_query(
                "INSERT OR IGNORE INTO dim_customer (customer_key, customer_name, customer_type, location_key) VALUES (?, ?, ?, ?)",
                (customer_key, customer_name, customer_type, location_key)
            )
        print(f"✓ Đã chèn {len(customer_data)} bản ghi vào dim_customer")
        
        # 5. Dữ liệu cho dim_store
        print("Chèn dữ liệu dim_store...")
        store_data = [
            (1, 1, "024-1234567"),
            (2, 2, "024-2345678"),
            (3, 3, "028-3456789"),
            (4, 4, "028-4567890"),
            (5, 5, "0236-5678901"),
        ]
        for store_key, location_key, phone_number in store_data:
            self.execute_query(
                "INSERT OR IGNORE INTO dim_store (store_key, location_key, phone_number) VALUES (?, ?, ?)",
                (store_key, location_key, phone_number)
            )
        print(f"✓ Đã chèn {len(store_data)} bản ghi vào dim_store")
        
        # 6. Dữ liệu cho fact_sales
        print("Chèn dữ liệu fact_sales...")
        sales_data = [
            (202401, 1, 1, 5, 250000),
            (202401, 2, 2, 3, 600000),
            (202401, 3, 1, 10, 200000),
            (202402, 1, 3, 7, 140000),
            (202402, 2, 4, 2, 3000000),
            (202403, 1, 5, 15, 75000),
            (202404, 4, 2, 4, 800000),
            (202405, 5, 1, 8, 400000),
        ]
        for time_key, product_key, customer_key, quantity_sold, revenue in sales_data:
            self.execute_query(
                "INSERT INTO fact_sales (time_key, product_key, customer_key, quantity_sold, revenue) VALUES (?, ?, ?, ?, ?)",
                (time_key, product_key, customer_key, quantity_sold, revenue)
            )
        print(f"✓ Đã chèn {len(sales_data)} bản ghi vào fact_sales")
        
        # 7. Dữ liệu cho fact_inventory
        print("Chèn dữ liệu fact_inventory...")
        inventory_data = [
            (202401, 1, 1, 100, 50),
            (202401, 2, 2, 80, 25),
            (202401, 3, 1, 200, 120),
            (202402, 1, 3, 150, 70),
            (202402, 2, 4, 50, 40),
            (202403, 1, 5, 300, 200),
            (202404, 4, 2, 60, 45),
            (202405, 5, 1, 250, 150),
        ]
        for time_key, product_key, store_key, import_qty, export_qty in inventory_data:
            self.execute_query(
                "INSERT INTO fact_inventory (time_key, product_key, store_key, import_quantity, export_quantity) VALUES (?, ?, ?, ?, ?)",
                (time_key, product_key, store_key, import_qty, export_qty)
            )
        print(f"✓ Đã chèn {len(inventory_data)} bản ghi vào fact_inventory")
    
    def create_indexes(self):
        """Tạo các chỉ mục để tối ưu hóa truy vấn"""
        print("\n=== Tạo các chỉ mục ===\n")
        
        indexes = [
            ("idx_dim_customer_location", "CREATE INDEX IF NOT EXISTS idx_dim_customer_location ON dim_customer(location_key)"),
            ("idx_dim_store_location", "CREATE INDEX IF NOT EXISTS idx_dim_store_location ON dim_store(location_key)"),
            ("idx_fact_sales_time", "CREATE INDEX IF NOT EXISTS idx_fact_sales_time ON fact_sales(time_key)"),
            ("idx_fact_sales_product", "CREATE INDEX IF NOT EXISTS idx_fact_sales_product ON fact_sales(product_key)"),
            ("idx_fact_sales_customer", "CREATE INDEX IF NOT EXISTS idx_fact_sales_customer ON fact_sales(customer_key)"),
            ("idx_fact_inventory_time", "CREATE INDEX IF NOT EXISTS idx_fact_inventory_time ON fact_inventory(time_key)"),
            ("idx_fact_inventory_product", "CREATE INDEX IF NOT EXISTS idx_fact_inventory_product ON fact_inventory(product_key)"),
            ("idx_fact_inventory_store", "CREATE INDEX IF NOT EXISTS idx_fact_inventory_store ON fact_inventory(store_key)"),
        ]
        
        for idx_name, query in indexes:
            self.execute_query(query)
            print(f"✓ Tạo chỉ mục {idx_name}")
    
    def show_schema_summary(self):
        """Hiển thị tóm tắt schema"""
        print("\n=== Tóm tắt Schema ===\n")
        
        self.cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        )
        tables = self.cursor.fetchall()
        
        for (table_name,) in tables:
            self.cursor.execute(f"PRAGMA table_info({table_name})")
            columns = self.cursor.fetchall()
            
            print(f"\nBảng: {table_name}")
            print("-" * 60)
            for col in columns:
                col_name, col_type, not_null, default, pk = col
                pk_mark = " (PRIMARY KEY)" if pk else ""
                print(f"  • {col_name}: {col_type}{pk_mark}")
    
    def get_table_count(self):
        """Lấy số bản ghi từ mỗi bảng"""
        print("\n=== Số lượng bản ghi ===\n")
        
        tables = ['dim_time', 'dim_location', 'dim_product', 'dim_customer', 
                  'dim_store', 'fact_sales', 'fact_inventory']
        
        for table in tables:
            self.cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = self.cursor.fetchone()[0]
            print(f"  {table}: {count} bản ghi")
    
    def initialize(self):
        """Khởi tạo toàn bộ Data Warehouse"""
        try:
            self.connect()
            self.create_dimension_tables()
            self.create_fact_tables()
            self.insert_sample_data()
            self.create_indexes()
            self.show_schema_summary()
            self.get_table_count()
            print("\n✓ Data Warehouse đã được khởi tạo thành công!")
        except Exception as e:
            print(f"✗ Lỗi trong quá trình khởi tạo: {e}")
        finally:
            self.disconnect()


if __name__ == "__main__":
    # Khởi tạo Data Warehouse
    dw = DataWarehouseInitializer("datawarehouse.db")
    dw.initialize()
