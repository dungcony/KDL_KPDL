"""
Bảng chiều sản phẩm (dim_product)
Lưu trữ thông tin về các sản phẩm được bán
"""

from databases.base import DatabaseBase


class DimProduct(DatabaseBase):
    """Quản lý bảng dim_product"""
    
    def create_table(self):
        """Tạo bảng dim_product"""
        print("Tạo bảng dim_product...")
        self.execute_query("""
            IF NOT EXISTS (SELECT * FROM information_schema.TABLES WHERE TABLE_NAME = 'dim_product')
            CREATE TABLE DW.dbo.dim_product (
                product_key INT PRIMARY KEY,
                description VARCHAR(MAX) NOT NULL,
                size VARCHAR(100),
                weight FLOAT,
                created_at DATETIME2 DEFAULT GETDATE()
            )
        """)
        print("✓ Bảng dim_product đã tạo")
    
    def insert_sample_data(self):
        """Chèn dữ liệu mẫu cho dim_product"""
        print("Chèn dữ liệu dim_product...")
        
        product_data = [
            (1, "Áo phông cotton", "M", 0.2),
            (2, "Quần jean", "L", 0.6),
            (3, "Căp sơn", "Free", 0.1),
            (4, "Giày thể thao", "42", 0.4),
            (5, "Tất lửng", "Free", 0.05),
        ]
        
        for product_key, description, size, weight in product_data:
            try:
                self.execute_query(
                    "INSERT INTO dim_product (product_key, description, size, weight) VALUES (?, ?, ?, ?)",
                    (product_key, description, size, weight)
                )
            except:
                # Skip if already exists
                pass
        
        print(f"✓ Đã chèn {len(product_data)} bản ghi vào dim_product")
