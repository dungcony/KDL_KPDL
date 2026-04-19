"""
Analysis Service - Phân tích dữ liệu theo các khía cạnh
Cung cấp các dịch vụ: phân tích doanh thu, tồn kho
"""

from .base_service import BaseService


class AnalysisService(BaseService):
    """Quản lý các service phân tích"""
    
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
