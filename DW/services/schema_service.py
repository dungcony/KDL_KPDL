"""
Schema Service - Xem schema (cấu trúc) của các bảng
Cung cấp các dịch vụ: xem schema một bảng, xem tất cả schema
"""


from config import get_all_tables
from .base_service import BaseService


class SchemaService(BaseService):
    """Quản lý các service xem schema"""
    
    def show_table_schema(self, table_name: str):
        """
        Hiển thị schema của một bảng
        
        Args:
            table_name: Tên bảng
        """
        if not self.connect():
            return
        
        try:
            self.cursor.execute(f"PRAGMA table_info({table_name})")
            columns = self.cursor.fetchall()
            
            if not columns:
                print(f"✗ Bảng '{table_name}' không tồn tại")
                return
            
            print(f"\n=== Schema của bảng: {table_name} ===\n")
            
            for col in columns:
                col_id, col_name, col_type, not_null, default, pk = col
                pk_mark = " (PRIMARY KEY)" if pk else ""
                nn_mark = " (NOT NULL)" if not_null else ""
                print(f"  • {col_name:<20} {col_type:<15}{pk_mark}{nn_mark}")
            
            # Hiển thị Foreign Keys
            self.cursor.execute(f"PRAGMA foreign_key_list({table_name})")
            fks = self.cursor.fetchall()
            
            if fks:
                print("\n  Foreign Keys:")
                for fk in fks:
                    _, _, table, from_col, to_col, _, _, _ = fk
                    print(f"    • {from_col} → {table}({to_col})")
            
        except sqlite3.Error as e:
            print(f"✗ Lỗi: {e}")
        finally:
            self.disconnect()
    
    def show_all_schemas(self):
        """Hiển thị schema của tất cả bảng"""
        tables = get_all_tables()
        
        for table in tables:
            self.show_table_schema(table)
            print()
