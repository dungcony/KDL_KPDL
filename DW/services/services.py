"""
Services cho Data Warehouse
Cung cấp các dịch vụ như khởi tạo, xem dữ liệu, xóa database, v.v.
"""

import sqlite3
import os
from typing import List, Dict
from config import get_all_tables


class DataWarehouseService:
    """Quản lý các service của Data Warehouse"""
    
    def __init__(self, db_path: str = "datawarehouse.db"):
        """
        Khởi tạo service
        
        Args:
            db_path: Đường dẫn tới file database
        """
        self.db_path = db_path
        self.conn = None
        self.cursor = None
    
    def connect(self):
        """Kết nối tới database"""
        if not os.path.exists(self.db_path):
            print(f"✗ Database không tồn tại: {self.db_path}")
            return False
        
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        return True
    
    def disconnect(self):
        """Ngắt kết nối database"""
        if self.conn:
            self.conn.close()
    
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
    
    def delete_database(self) -> bool:
        """
        Xóa database
        
        Returns:
            True nếu xóa thành công, False nếu không
        """
        if not os.path.exists(self.db_path):
            print(f"✗ Database không tồn tại: {self.db_path}")
            return False
        
        try:
            confirm = input(f"\n⚠️  Bạn có chắc muốn xóa {self.db_path}? (yes/no): ").lower()
            
            if confirm == 'yes':
                os.remove(self.db_path)
                print(f"✓ Database đã bị xóa: {self.db_path}")
                return True
            else:
                print("✗ Hủy bỏ xóa database")
                return False
        except Exception as e:
            print(f"✗ Lỗi khi xóa database: {e}")
            return False
    
    def execute_custom_query(self, query: str):
        """
        Thực thi câu lệnh SQL tùy chỉnh
        
        Args:
            query: Câu lệnh SQL
        """
        if not self.connect():
            return
        
        try:
            print(f"\nThực thi: {query}\n")
            self.cursor.execute(query)
            
            # Nếu là SELECT, hiển thị kết quả
            if query.strip().upper().startswith('SELECT'):
                columns = [desc[0] for desc in self.cursor.description]
                rows = self.cursor.fetchall()
                
                print(" | ".join(columns))
                print("-" * (len(" | ".join(columns)) + 20))
                
                for row in rows:
                    print(" | ".join(str(val) for val in row))
                
                print(f"\nTổng: {len(rows)} bản ghi")
            else:
                self.conn.commit()
                print(f"✓ Thực thi thành công")
            
        except sqlite3.Error as e:
            print(f"✗ Lỗi: {e}")
        finally:
            self.disconnect()
    
    def get_summary_statistics(self):
        """Hiển thị thống kê tổng hợp"""
        if not self.connect():
            return
        
        try:
            print("\n=== Thống kê tổng hợp ===\n")
            
            # Tổng doanh thu
            self.cursor.execute("SELECT SUM(revenue) FROM fact_sales")
            total_revenue = self.cursor.fetchone()[0]
            print(f"Tổng doanh thu: {total_revenue:,.0f} VNĐ" if total_revenue else "Tổng doanh thu: 0 VNĐ")
            
            # Tổng số lượng bán
            self.cursor.execute("SELECT SUM(quantity_sold) FROM fact_sales")
            total_quantity = self.cursor.fetchone()[0]
            print(f"Tổng số lượng bán: {total_quantity} sản phẩm" if total_quantity else "Tổng số lượng bán: 0")
            
            # Tổng nhập kho
            self.cursor.execute("SELECT SUM(import_quantity) FROM fact_inventory")
            total_import = self.cursor.fetchone()[0]
            print(f"Tổng nhập kho: {total_import} sản phẩm" if total_import else "Tổng nhập kho: 0")
            
            # Tổng xuất kho
            self.cursor.execute("SELECT SUM(export_quantity) FROM fact_inventory")
            total_export = self.cursor.fetchone()[0]
            print(f"Tổng xuất kho: {total_export} sản phẩm" if total_export else "Tổng xuất kho: 0")
            
            # Số khách hàng
            self.cursor.execute("SELECT COUNT(*) FROM dim_customer")
            customer_count = self.cursor.fetchone()[0]
            print(f"Số khách hàng: {customer_count}")
            
            # Số sản phẩm
            self.cursor.execute("SELECT COUNT(*) FROM dim_product")
            product_count = self.cursor.fetchone()[0]
            print(f"Số sản phẩm: {product_count}")
            
            # Số cửa hàng
            self.cursor.execute("SELECT COUNT(*) FROM dim_store")
            store_count = self.cursor.fetchone()[0]
            print(f"Số cửa hàng: {store_count}")
            
            # Số địa điểm
            self.cursor.execute("SELECT COUNT(*) FROM dim_location")
            location_count = self.cursor.fetchone()[0]
            print(f"Số địa điểm: {location_count}")
            
        except sqlite3.Error as e:
            print(f"✗ Lỗi: {e}")
        finally:
            self.disconnect()
    
    def get_sales_by_customer(self):
        """Hiển thị doanh thu theo khách hàng"""
        if not self.connect():
            return
        
        try:
            print("\n=== Doanh thu theo khách hàng ===\n")
            
            query = """
            SELECT 
                c.customer_key,
                c.customer_name,
                c.customer_type,
                SUM(fs.quantity_sold) as total_quantity,
                SUM(fs.revenue) as total_revenue
            FROM fact_sales fs
            JOIN dim_customer c ON fs.customer_key = c.customer_key
            GROUP BY c.customer_key, c.customer_name, c.customer_type
            ORDER BY total_revenue DESC
            """
            
            self.cursor.execute(query)
            rows = self.cursor.fetchall()
            
            print(f"{'Key':<5} | {'Tên khách hàng':<20} | {'Loại':<15} | {'SL':<5} | {'Doanh thu':<15}")
            print("-" * 75)
            
            for row in rows:
                key, name, ctype, qty, revenue = row
                print(f"{key:<5} | {name:<20} | {ctype:<15} | {qty:<5} | {revenue:>15,.0f}")
            
        except sqlite3.Error as e:
            print(f"✗ Lỗi: {e}")
        finally:
            self.disconnect()
    
    def get_inventory_by_store(self):
        """Hiển thị tồn kho theo cửa hàng"""
        if not self.connect():
            return
        
        try:
            print("\n=== Tồn kho theo cửa hàng ===\n")
            
            query = """
            SELECT 
                s.store_key,
                l.city,
                s.phone_number,
                SUM(fi.import_quantity) as total_import,
                SUM(fi.export_quantity) as total_export,
                (SUM(fi.import_quantity) - SUM(fi.export_quantity)) as stock
            FROM fact_inventory fi
            JOIN dim_store s ON fi.store_key = s.store_key
            JOIN dim_location l ON s.location_key = l.location_key
            GROUP BY s.store_key, l.city, s.phone_number
            ORDER BY stock DESC
            """
            
            self.cursor.execute(query)
            rows = self.cursor.fetchall()
            
            print(f"{'Key':<5} | {'Thành phố':<15} | {'Phone':<15} | {'Nhập':<7} | {'Xuất':<7} | {'Tồn':<7}")
            print("-" * 70)
            
            for row in rows:
                key, city, phone, imp, exp, stock = row
                print(f"{key:<5} | {city:<15} | {phone:<15} | {imp:<7} | {exp:<7} | {stock:<7}")
            
        except sqlite3.Error as e:
            print(f"✗ Lỗi: {e}")
        finally:
            self.disconnect()
