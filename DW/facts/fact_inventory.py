"""
Bảng sự kiện kho (fact_inventory)
Lưu trữ các sự kiện liên quan đến nhập và xuất kho
"""

from databases.base import DatabaseBase


class FactInventory(DatabaseBase):
    """Quản lý bảng fact_inventory"""
    
    def create_table(self):
        """Tạo bảng fact_inventory"""
        print("Tạo bảng fact_inventory...")
        self.execute_query("""
            IF NOT EXISTS (SELECT * FROM information_schema.TABLES WHERE TABLE_NAME = 'fact_inventory')
            CREATE TABLE DW.dbo.fact_inventory (
                inventory_key INT PRIMARY KEY IDENTITY(1,1),
                time_key INT NOT NULL,
                product_key INT NOT NULL,
                store_key INT NOT NULL,
                import_quantity INT NOT NULL DEFAULT 0,
                export_quantity INT NOT NULL DEFAULT 0,
                created_at DATETIME DEFAULT GETDATE(),
                FOREIGN KEY (time_key) REFERENCES DW.dbo.dim_time(time_key),
                FOREIGN KEY (product_key) REFERENCES DW.dbo.dim_product(product_key),
                FOREIGN KEY (store_key) REFERENCES DW.dbo.dim_store(store_key)
            )
        """)
        print("✓ Bảng fact_inventory đã tạo")
    
    def insert_sample_data(self):
        """Chèn dữ liệu mẫu cho fact_inventory"""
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
        """Tạo chỉ mục cho fact_inventory"""
        print("Tạo chỉ mục cho fact_inventory...")
        indexes = [
            ("idx_fact_inventory_time", "IF NOT EXISTS (SELECT name FROM sys.indexes WHERE name = 'idx_fact_inventory_time') CREATE INDEX idx_fact_inventory_time ON fact_inventory(time_key)"),
            ("idx_fact_inventory_product", "IF NOT EXISTS (SELECT name FROM sys.indexes WHERE name = 'idx_fact_inventory_product') CREATE INDEX idx_fact_inventory_product ON fact_inventory(product_key)"),
            ("idx_fact_inventory_store", "IF NOT EXISTS (SELECT name FROM sys.indexes WHERE name = 'idx_fact_inventory_store') CREATE INDEX idx_fact_inventory_store ON fact_inventory(store_key)"),
        ]
        
        for idx_name, query in indexes:
            self.execute_query(query)
            print(f"✓ Chỉ mục {idx_name} đã tạo")
