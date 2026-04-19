"""
Data View Service - Xem dữ liệu từ các bảng
Cung cấp các dịch vụ: xem dữ liệu bảng, xem số bản ghi
"""

from config import get_all_tables
from .base_service import BaseService


class DataViewService(BaseService):
    """Quản lý các service xem dữ liệu"""
    
    def show_table_data(self, table_name: str, limit: int = 10):
        """
        Hiển thị dữ liệu từ một bảng
        
        Args:
            table_name: Tên bảng
            limit: Số bản ghi tối đa cần hiển thị
        """
        if not self.connect():
            return
        
        try:
            # Lấy schema
            self.cursor.execute(f"PRAGMA table_info({table_name})")
            columns = self.cursor.fetchall()
            
            if not columns:
                print(f"✗ Bảng '{table_name}' không tồn tại")
                return
            
            column_names = [col[1] for col in columns]
            
            # Lấy dữ liệu
            self.cursor.execute(f"SELECT * FROM {table_name} LIMIT {limit}")
            rows = self.cursor.fetchall()
            
            # Hiển thị
            print(f"\n=== Bảng: {table_name} ===\n")
            print(" | ".join(column_names))
            print("-" * (len(" | ".join(column_names)) + 20))
            
            for row in rows:
                print(" | ".join(str(val) for val in row))
            
            # Hiển thị tổng số bản ghi
            self.cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            total = self.cursor.fetchone()[0]
            print(f"\nTổng: {total} bản ghi (hiển thị {min(len(rows), limit)})")
            
        except sqlite3.Error as e:
            print(f"✗ Lỗi: {e}")
        finally:
            self.disconnect()
    
    def show_all_tables_count(self):
        """Hiển thị số bản ghi từ tất cả bảng"""
        if not self.connect():
            return
        
        try:
            print("\n=== Số bản ghi từ tất cả bảng ===\n")
            
            tables = get_all_tables()
            
            total_all = 0
            for table in tables:
                self.cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = self.cursor.fetchone()[0]
                print(f"  {table:<20} : {count:>5} bản ghi")
                total_all += count
            
            print(f"\n  {'TỔNG CỘNG':<20} : {total_all:>5} bản ghi")
            
        except sqlite3.Error as e:
            print(f"✗ Lỗi: {e}")
        finally:
            self.disconnect()
