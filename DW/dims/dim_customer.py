"""
Bảng chiều khách hàng (dim_customer)
Lưu trữ thông tin liên quan đến khách hàng
"""

from databases.base import DatabaseBase


class DimCustomer(DatabaseBase):
    """Quản lý bảng dim_customer"""
    
    def create_table(self):
        """Tạo bảng dim_customer"""
        print("Tạo bảng dim_customer...")
        self.execute_query("""
            IF NOT EXISTS (SELECT * FROM information_schema.TABLES WHERE TABLE_NAME = 'dim_customer')
            CREATE TABLE DW.dbo.dim_customer (
                customer_key INT PRIMARY KEY,
                customer_name VARCHAR(MAX) NOT NULL,
                customer_type VARCHAR(50) NOT NULL CHECK (customer_type IN ('tourist', 'postal', 'tourist_postal')),
                location_key INT NOT NULL,
                created_at DATETIME2 DEFAULT GETDATE(),
                FOREIGN KEY (location_key) REFERENCES DW.dbo.dim_location(location_key)
            )
        """)
        print("✓ Bảng dim_customer đã tạo")
    
    def insert_sample_data(self):
        """Chèn dữ liệu mẫu cho dim_customer"""
        print("Chèn dữ liệu dim_customer...")
        
        customer_data = [
            (1, "Nguyễn Văn A", "tourist", 1),
            (2, "Trần Thị B", "postal", 2),
            (3, "Phạm Văn C", "tourist_postal", 3),
            (4, "Hoàng Thị D", "tourist", 4),
            (5, "Võ Văn E", "postal", 5),
        ]
        
        for customer_key, customer_name, customer_type, location_key in customer_data:
            try:
                self.execute_query(
                    "INSERT INTO dim_customer (customer_key, customer_name, customer_type, location_key) VALUES (?, ?, ?, ?)",
                    (customer_key, customer_name, customer_type, location_key)
                )
            except:
                pass
        
        print(f"✓ Đã chèn {len(customer_data)} bản ghi vào dim_customer")
    
    def create_indexes(self):
        """Tạo chỉ mục cho dim_customer"""
        print("Tạo chỉ mục idx_dim_customer_location...")
        self.execute_query("""
            IF NOT EXISTS (SELECT name FROM sys.indexes WHERE name = 'idx_dim_customer_location')
            CREATE INDEX idx_dim_customer_location ON dim_customer(location_key)
        """)
        print("✓ Chỉ mục đã tạo")
