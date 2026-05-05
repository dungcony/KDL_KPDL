"""
InitializationService - Khởi tạo toàn bộ Data Warehouse
"""

from dims import DimTime, DimProduct, DimLocation, DimCustomer, DimStore
from facts import FactSales, FactInventory
from config import get_all_tables
from .base_service import BaseService


class CreateDWService(BaseService):
    """Service khởi tạo toàn bộ Data Warehouse"""
    
    def __init__(self, database: str = None):
        """
        Khởi tạo CreateDWService
        
        Args:
            database (str): Tên database muốn kết nối, mặc định là 'DW'
        """
        super().__init__(database or 'DW')
    
    def create_all_tables(self):
        """Khởi tạo tất cả bảng Dimension và Fact"""
        try:
            if not self.connect():
                return
            
            # Tạo các bảng Dimension
            print("\n=== Tạo các bảng Dimension ===\n")
        
            
            dim_location = DimLocation(self.cursor, self.conn)
            dim_location.create_table()
            dim_location.insert_sample_data()
            print()
            
            dim_time = DimTime(self.cursor, self.conn)
            dim_time.create_table()
            dim_time.insert_sample_data()
            print()
            
            dim_product = DimProduct(self.cursor, self.conn)
            dim_product.create_table()
            dim_product.insert_sample_data()
            print()
            
            dim_customer = DimCustomer(self.cursor, self.conn)
            dim_customer.create_table()
            dim_customer.insert_sample_data()
            dim_customer.create_indexes()
            print()
            
            dim_store = DimStore(self.cursor, self.conn)
            dim_store.create_table()
            dim_store.insert_sample_data()
            dim_store.create_indexes()
            print()
            
            # Tạo các bảng Fact
            print("=== Tạo các bảng Fact ===\n")
            
            fact_sales = FactSales(self.cursor, self.conn)
            fact_sales.create_table()
            fact_sales.insert_sample_data()
            fact_sales.create_indexes()
            print()
            
            fact_inventory = FactInventory(self.cursor, self.conn)
            fact_inventory.create_table()
            fact_inventory.insert_sample_data()
            fact_inventory.create_indexes()
            print()
            
            # Hiển thị thông tin
            self.show_summary()
            
            print("\n✓ Data Warehouse đã được khởi tạo thành công!")
            
        except Exception as e:
            print(f"\n✗ Lỗi trong quá trình khởi tạo: {e}")
        finally:
            self.disconnect()
    
    def show_summary(self):
        """Hiển thị tóm tắt schema và số lượng bản ghi"""
        print("\n=== Tóm tắt ===\n")
        
        tables = get_all_tables()
        
        for table in tables:
            self.cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = self.cursor.fetchone()[0]
            print(f"  {table}: {count} bản ghi")
