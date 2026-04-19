"""
Bảng chiều cửa hàng (dim_store)
Chứa thông tin về các cửa hàng do doanh nghiệp vận hành
"""

from databases.base import DatabaseBase


class DimStore(DatabaseBase):
    """Quản lý bảng dim_store"""
    
    def create_table(self):
        """Tạo bảng dim_store"""
        print("Tạo bảng dim_store...")
        self.execute_query("""
            IF NOT EXISTS (SELECT * FROM information_schema.TABLES WHERE TABLE_NAME = 'dim_store')
            CREATE TABLE DW.dbo.dim_store (
                store_key INT PRIMARY KEY,
                location_key INT NOT NULL,
                phone_number VARCHAR(20),
                created_at DATETIME DEFAULT GETDATE(),
                FOREIGN KEY (location_key) REFERENCES DW.dbo.dim_location(location_key)
            )
        """)
        print("✓ Bảng dim_store đã tạo")
    
    def insert_sample_data(self):
        """Chèn dữ liệu mẫu cho dim_store"""
        print("Chèn dữ liệu dim_store...")
        
        store_data = [
            (1, 1, "024-1234567"),
            (2, 2, "024-2345678"),
            (3, 3, "028-3456789"),
            (4, 4, "028-4567890"),
            (5, 5, "0236-5678901"),
        ]
        
        for store_key, location_key, phone_number in store_data:
            try:
                self.execute_query(
                    "INSERT INTO dim_store (store_key, location_key, phone_number) VALUES (?, ?, ?)",
                    (store_key, location_key, phone_number)
                )
            except:
                pass
        
        print(f"✓ Đã chèn {len(store_data)} bản ghi vào dim_store")
    
    def create_indexes(self):
        """Tạo chỉ mục cho dim_store"""
        print("Tạo chỉ mục idx_dim_store_location...")
        self.execute_query("""
            IF NOT EXISTS (SELECT name FROM sys.indexes WHERE name = 'idx_dim_store_location')
            CREATE INDEX idx_dim_store_location ON dim_store(location_key)
        """)
        print("✓ Chỉ mục đã tạo")
