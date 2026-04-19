"""
Bảng chiều địa điểm (dim_location)
Bảng chiều thứ cấp, chứa thông tin về các địa điểm địa lý (bang và thành phố)
"""

from databases.base import DatabaseBase


class DimLocation(DatabaseBase):
    """Quản lý bảng dim_location"""
    
    def create_table(self):
        """Tạo bảng dim_location"""
        print("Tạo bảng dim_location...")
        self.execute_query("""
            IF NOT EXISTS (SELECT * FROM information_schema.TABLES WHERE TABLE_NAME = 'dim_location')
            CREATE TABLE DW.dbo.dim_location (
                location_key INT PRIMARY KEY,
                state VARCHAR(100) NOT NULL,
                city VARCHAR(100) NOT NULL,
                created_at DATETIME2 DEFAULT GETDATE(),
                UNIQUE(state, city)
            )
        """)
        print("✓ Bảng dim_location đã tạo")
    
    def insert_sample_data(self):
        """Chèn dữ liệu mẫu cho dim_location"""
        print("Chèn dữ liệu dim_location...")
        
        location_data = [
            (1, "Hà Nội", "Hoàn Kiếm"),
            (2, "Hà Nội", "Ba Đình"),
            (3, "Hồ Chí Minh", "Quận 1"),
            (4, "Hồ Chí Minh", "Quận 3"),
            (5, "Đà Nẵng", "Hải Châu"),
        ]
        
        for location_key, state, city in location_data:
            try:
                self.execute_query(
                    "INSERT INTO dim_location (location_key, state, city) VALUES (?, ?, ?)",
                    (location_key, state, city)
                )
            except:
                pass
        
        print(f"✓ Đã chèn {len(location_data)} bản ghi vào dim_location")
