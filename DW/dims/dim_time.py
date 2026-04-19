"""
Bảng chiều thời gian (dim_time)
Chứa thông tin về thời gian, hỗ trợ phân tích ở nhiều cấp độ (năm, quý, tháng)
"""

from databases.base import DatabaseBase


class DimTime(DatabaseBase):
    """Quản lý bảng dim_time"""
    
    def create_table(self):
        """Tạo bảng dim_time"""
        print("Tạo bảng dim_time...")
        self.execute_query("""
            IF NOT EXISTS (SELECT * FROM information_schema.TABLES WHERE TABLE_NAME = 'dim_time')
            CREATE TABLE DW.dbo.dim_time (
                time_key INT PRIMARY KEY,
                year INT NOT NULL,
                quarter INT NOT NULL,
                month INT NOT NULL,
                created_at DATETIME2 DEFAULT GETDATE(),
                UNIQUE(year, quarter, month)
            )
        """)
        print("✓ Bảng dim_time đã tạo")
    
    def insert_sample_data(self):
        """Chèn dữ liệu mẫu cho dim_time"""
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
            try:
                self.execute_query(
                    "INSERT INTO dim_time (time_key, year, quarter, month) VALUES (?, ?, ?, ?)",
                    (time_key, year, quarter, month)
                )
            except:
                # Skip if already exists
                pass
        
        print(f"✓ Đã chèn {len(time_data)} bản ghi vào dim_time")
