"""
Bảng sự kiện bán hàng (fact_sales)
Lưu trữ các sự kiện giao dịch bán hàng
"""

from databases.base import DatabaseBase


class FactSales(DatabaseBase):
    """Quản lý bảng fact_sales"""
    
    def create_table(self):
        """Tạo bảng fact_sales"""
        print("Tạo bảng fact_sales...")
        self.execute_query("""
            IF NOT EXISTS (SELECT * FROM information_schema.TABLES WHERE TABLE_NAME = 'fact_sales')
            CREATE TABLE DW.dbo.fact_sales (
                sales_key INT PRIMARY KEY IDENTITY(1,1),
                time_key INT NOT NULL,
                product_key INT NOT NULL,
                customer_key INT NOT NULL,
                quantity_sold INT NOT NULL,
                revenue FLOAT NOT NULL,
                created_at DATETIME DEFAULT GETDATE(),
                FOREIGN KEY (time_key) REFERENCES DW.dbo.dim_time(time_key),
                FOREIGN KEY (product_key) REFERENCES DW.dbo.dim_product(product_key),
                FOREIGN KEY (customer_key) REFERENCES DW.dbo.dim_customer(customer_key)
            )
        """)
        print("✓ Bảng fact_sales đã tạo")
    
    def insert_sample_data(self):
        """Chèn dữ liệu mẫu cho fact_sales"""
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
    
    def create_indexes(self):
        """Tạo chỉ mục cho fact_sales"""
        print("Tạo chỉ mục cho fact_sales...")
        indexes = [
            ("idx_fact_sales_time", "IF NOT EXISTS (SELECT name FROM sys.indexes WHERE name = 'idx_fact_sales_time') CREATE INDEX idx_fact_sales_time ON fact_sales(time_key)"),
            ("idx_fact_sales_product", "IF NOT EXISTS (SELECT name FROM sys.indexes WHERE name = 'idx_fact_sales_product') CREATE INDEX idx_fact_sales_product ON fact_sales(product_key)"),
            ("idx_fact_sales_customer", "IF NOT EXISTS (SELECT name FROM sys.indexes WHERE name = 'idx_fact_sales_customer') CREATE INDEX idx_fact_sales_customer ON fact_sales(customer_key)"),
        ]
        
        for idx_name, query in indexes:
            self.execute_query(query)
            print(f"✓ Chỉ mục {idx_name} đã tạo")
