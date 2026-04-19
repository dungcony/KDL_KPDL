"""
Statistics Service - Xem thống kê tổng hợp
Cung cấp các dịch vụ: thống kê KPI chính của Data Warehouse
"""


from .base_service import BaseService


class StatisticsService(BaseService):
    """Quản lý các service thống kê"""
    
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
