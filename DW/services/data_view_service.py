"""
Data View Service - Xem dữ liệu từ các bảng OLAP
Cung cấp các dịch vụ xem dữ liệu từ các bảng Dimension, Fact và Data Cube
"""

from config import get_all_tables
from .base_service import BaseService


class DataViewService(BaseService):
    """Quản lý các service xem dữ liệu"""
    
    def __init__(self, database: str = None):
        """
        Khởi tạo DataViewService
        
        Args:
            database (str): Tên database muốn kết nối (mặc định: DW)
        """
        super().__init__(database)
    
    # ==================== SALES VIEWS ====================
    
    def view_sales_total_summary(self, limit: int = 10):
        """Xem tổng doanh thu toàn bộ (Sales_0D_All)"""
        self._view_table_data("dbo.Sales_0D_All", limit, 
                             "Tổng doanh thu toàn bộ")
    
    def view_sales_by_year(self, limit: int = 10):
        """Xem doanh thu theo năm (Sales_1D_Year)"""
        self._view_table_data("dbo.Sales_1D_Year", limit,
                             "Doanh thu theo năm")
    
    def view_sales_by_year_product(self, limit: int = 10):
        """Xem doanh thu theo năm và sản phẩm (Sales_2D_Year_Product)"""
        self._view_table_data("dbo.Sales_2D_Year_Product", limit,
                             "Doanh thu theo năm & sản phẩm")
    
    def view_sales_by_year_product_customer_type(self, limit: int = 10):
        """Xem doanh thu theo năm, sản phẩm, loại khách hàng (Sales_3D_Year_Product_CustomerType)"""
        self._view_table_data("dbo.Sales_3D_Year_Product_CustomerType", limit,
                             "Doanh thu theo năm, sản phẩm & loại khách hàng")
    
    def view_sales_details(self, limit: int = 10):
        """Xem chi tiết doanh thu: tháng, sản phẩm, khách hàng, thành phố"""
        self._view_table_data("dbo.Sales_4D_Month_Product_CustomerKey_City", limit,
                             "Chi tiết doanh thu (tháng, sản phẩm, khách, thành phố)")
    
    def view_sales_by_product(self, limit: int = 10):
        """Xem doanh thu theo sản phẩm"""
        self._view_table_data("dbo.Sales_1D_Product", limit,
                             "Doanh thu theo sản phẩm")
    
    def view_sales_by_customer_type(self, limit: int = 10):
        """Xem doanh thu theo loại khách hàng (Du lịch vs Bưu điện)"""
        self._view_table_data("dbo.Sales_1D_CustomerType", limit,
                             "Doanh thu theo loại khách hàng")
    
    def view_sales_by_customer_key(self, limit: int = 10):
        """Xem doanh thu theo khách hàng cụ thể"""
        self._view_table_data("dbo.Sales_1D_CustomerKey", limit,
                             "Doanh thu theo khách hàng cụ thể")
    
    def view_sales_by_location(self, limit: int = 10):
        """Xem doanh thu theo khu vực (bang)"""
        self._view_table_data("dbo.Sales_1D_State", limit,
                             "Doanh thu theo khu vực")
    
    def view_sales_by_city(self, limit: int = 10):
        """Xem doanh thu theo thành phố"""
        self._view_table_data("dbo.Sales_1D_City", limit,
                             "Doanh thu theo thành phố")
    
    # ==================== INVENTORY VIEWS ====================
    
    def view_inventory_total_summary(self, limit: int = 10):
        """Xem tổng tồn kho toàn bộ (Inventory_0D_All)"""
        self._view_table_data("dbo.Inventory_0D_All", limit,
                             "Tổng tồn kho toàn bộ")
    
    def view_inventory_by_year(self, limit: int = 10):
        """Xem tồn kho theo năm (Inventory_1D_Year)"""
        self._view_table_data("dbo.Inventory_1D_Year", limit,
                             "Tồn kho theo năm")
    
    def view_inventory_by_year_product(self, limit: int = 10):
        """Xem tồn kho theo năm và sản phẩm (Inventory_2D_Year_Product)"""
        self._view_table_data("dbo.Inventory_2D_Year_Product", limit,
                             "Tồn kho theo năm & sản phẩm")
    
    def view_inventory_by_year_product_store(self, limit: int = 10):
        """Xem tồn kho theo năm, sản phẩm, cửa hàng (Inventory_3D_Year_Product_Store)"""
        self._view_table_data("dbo.Inventory_3D_Year_Product_Store", limit,
                             "Tồn kho theo năm, sản phẩm & cửa hàng")
    
    def view_inventory_details(self, limit: int = 10):
        """Xem chi tiết tồn kho: tháng, sản phẩm, cửa hàng, thành phố"""
        self._view_table_data("dbo.Inventory_4D_Month_Product_Store_City", limit,
                             "Chi tiết tồn kho (tháng, sản phẩm, cửa hàng, thành phố)")
    
    # ==================== DIMENSION VIEWS ====================
    
    def view_dim_time(self, limit: int = 10):
        """Xem bảng chiều thời gian"""
        self._view_table_data("DW.dbo.dim_time", limit,
                             "Bảng chiều thời gian")
    
    def view_dim_product(self, limit: int = 10):
        """Xem bảng chiều sản phẩm"""
        self._view_table_data("DW.dbo.dim_product", limit,
                             "Bảng chiều sản phẩm")
    
    def view_dim_customer(self, limit: int = 10):
        """Xem bảng chiều khách hàng"""
        self._view_table_data("DW.dbo.dim_customer", limit,
                             "Bảng chiều khách hàng")
    
    def view_dim_store(self, limit: int = 10):
        """Xem bảng chiều cửa hàng"""
        self._view_table_data("DW.dbo.dim_store", limit,
                             "Bảng chiều cửa hàng")
    
    def view_dim_location(self, limit: int = 10):
        """Xem bảng chiều vị trí"""
        self._view_table_data("DW.dbo.dim_location", limit,
                             "Bảng chiều vị trí")
    
    # ==================== FACT VIEWS ====================
    
    def view_fact_sales(self, limit: int = 10):
        """Xem bảng sự kiện bán hàng"""
        self._view_table_data("DW.dbo.fact_sales", limit,
                             "Bảng sự kiện bán hàng")
    
    def view_fact_inventory(self, limit: int = 10):
        """Xem bảng sự kiện tồn kho"""
        self._view_table_data("DW.dbo.fact_inventory", limit,
                             "Bảng sự kiện tồn kho")
    
    # ==================== HELPER METHODS ====================
    
    def _view_table_data(self, table_name: str, limit: int = 10, title: str = None):
        """
        Hiển thị dữ liệu từ một bảng
        
        Args:
            table_name: Tên bảng đầy đủ (schema.table)
            limit: Số bản ghi tối đa cần hiển thị
            title: Tiêu đề hiển thị
        """
        if not self.connect():
            return
        
        try:
            # Lấy schema
            schema_query = f"""
                SELECT COLUMN_NAME, DATA_TYPE 
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_SCHEMA = 'dbo' AND TABLE_NAME = '{table_name.split('.')[-1]}'
                ORDER BY ORDINAL_POSITION
            """
            self.cursor.execute(schema_query)
            columns = self.cursor.fetchall()
            
            if not columns:
                print(f"✗ Bảng '{table_name}' không tồn tại")
                return
            
            column_names = [col[0] for col in columns]
            
            # Lấy dữ liệu
            columns_str = ", ".join(column_names)
            data_query = f"SELECT TOP {limit} {columns_str} FROM {table_name}"
            self.cursor.execute(data_query)
            rows = self.cursor.fetchall()
            
            # Hiển thị
            display_title = title or f"Bảng: {table_name}"
            print(f"\n{'='*80}")
            print(f"  {display_title}")
            print(f"{'='*80}\n")
            
            # In header
            header = " | ".join(f"{col[0]:<15}" for col in columns)
            print(header)
            print("-" * len(header))
            
            # In dữ liệu
            for row in rows:
                values = []
                for val in row:
                    if val is None:
                        values.append("NULL")
                    elif isinstance(val, (int, float)):
                        values.append(f"{val:>14}")
                    else:
                        values.append(f"{str(val):<15}")
                print(" | ".join(values))
            
            # Hiển thị tổng số bản ghi
            count_query = f"SELECT COUNT(*) FROM {table_name}"
            self.cursor.execute(count_query)
            total = self.cursor.fetchone()[0]
            print(f"\nTổng: {total} bản ghi (hiển thị {min(len(rows), limit)})")
            
        except Exception as e:
            print(f"✗ Lỗi: {e}")
        finally:
            self.disconnect()
    
    def show_all_tables_count(self):
        """Hiển thị số bản ghi từ tất cả bảng"""
        if not self.connect():
            return
        
        try:
            print("\n" + "="*60)
            print("  SỐ BẢN GHI TỪ TẤT CẢ BẢNG")
            print("="*60 + "\n")
            
            tables = get_all_tables()
            
            total_all = 0
            for table in tables:
                count_query = f"SELECT COUNT(*) FROM {table}"
                self.cursor.execute(count_query)
                count = self.cursor.fetchone()[0]
                print(f"  {table:<30} : {count:>8} bản ghi")
                total_all += count
            
            print(f"\n  {'TỔNG CỘNG':<30} : {total_all:>8} bản ghi")
            
        except Exception as e:
            print(f"✗ Lỗi: {e}")
        finally:
            self.disconnect()
    
    def get_available_views(self) -> list:
        """
        Lấy danh sách các lựa chọn xem có sẵn
        Hàm này đã được thay thế bằng get_all_olap_tables()
        
        Returns:
            list: Danh sách (tên_lựa_chọn, tên_hàm, mô_tả)
        """
        # Giữ lại cho compatibility, nhưng không còn dùng nữa
        return []
    
    def get_all_olap_tables(self, database: str = 'OLAP') -> dict:
        """
        Lấy tất cả các bảng OLAP từ database
        
        Args:
            database (str): Tên database OLAP
        
        Returns:
            dict: Dict chứa các bảng được phân loại
                {
                    'sales': [(table_name, description), ...],
                    'inventory': [(table_name, description), ...],
                    'all': [(table_name, description), ...]
                }
        """
        # Kết nối đến OLAP database
        dw_service = DataViewService(database)
        if not dw_service.connect():
            return {'sales': [], 'inventory': [], 'all': []}
        
        try:
            # Lấy tất cả các bảng từ database
            query = """
                SELECT TABLE_NAME 
                FROM INFORMATION_SCHEMA.TABLES 
                WHERE TABLE_TYPE = 'BASE TABLE' AND TABLE_SCHEMA = 'dbo'
                ORDER BY TABLE_NAME
            """
            dw_service.cursor.execute(query)
            tables = dw_service.cursor.fetchall()
            
            sales_tables = []
            inventory_tables = []
            all_tables = []
            
            for (table_name,) in tables:
                # Phân loại bảng
                if table_name.startswith('Sales_'):
                    description = self._get_table_description(table_name)
                    sales_tables.append((table_name, description))
                    all_tables.append((table_name, description))
                elif table_name.startswith('Inventory_'):
                    description = self._get_table_description(table_name)
                    inventory_tables.append((table_name, description))
                    all_tables.append((table_name, description))
                elif table_name.startswith('dim_') or table_name.startswith('fact_'):
                    # Bảng Dimension và Fact từ DW
                    description = self._get_table_description(table_name)
                    all_tables.append((table_name, description))
            
            return {
                'sales': sales_tables,
                'inventory': inventory_tables,
                'dimensions': [t for t in all_tables if 'dim_' in t[0]],
                'facts': [t for t in all_tables if 'fact_' in t[0]],
                'all': all_tables
            }
        
        except Exception as e:
            print(f"✗ Lỗi khi lấy danh sách bảng: {e}")
            return {'sales': [], 'inventory': [], 'all': []}
        finally:
            dw_service.disconnect()
    
    def _get_table_description(self, table_name: str) -> str:
        """
        Tạo mô tả cho một bảng dựa vào tên của nó
        
        Args:
            table_name: Tên bảng
        
        Returns:
            str: Mô tả
        """
        # Xóa tiền tố
        name = table_name.replace('Sales_', '').replace('Inventory_', '')
        
        # Phân loại dựa vào pattern
        if '0D' in name:
            return "Tổng hợp toàn bộ (apex cuboid)"
        elif '1D' in name:
            return "Tổng hợp theo 1 chiều"
        elif '2D' in name:
            return "Tổng hợp theo 2 chiều"
        elif '3D' in name:
            return "Tổng hợp theo 3 chiều"
        elif '4D' in name:
            return "Tổng hợp theo 4 chiều"
        elif 'Year' in name:
            return "Phân tích theo năm"
        elif 'Month' in name:
            return "Phân tích theo tháng"
        elif 'Quarter' in name:
            return "Phân tích theo quý"
        elif 'Product' in name:
            return "Phân tích theo sản phẩm"
        elif 'Customer' in name:
            return "Phân tích theo khách hàng"
        elif 'Store' in name:
            return "Phân tích theo cửa hàng"
        elif 'City' in name or 'State' in name:
            return "Phân tích theo vị trí"
        else:
            return "Chi tiết bảng dữ liệu"
