#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script chính khởi tạo Data Warehouse
Menu tương tác để lựa chọn các service
"""

from services import (
    InitializationService,
    DataViewService, 
    SchemaService, 
    StatisticsService, 
    AnalysisService, 
    DatabaseService, 
    QueryService
)
from config import get_all_tables


class DataWarehouseInitializer:
    """Quản lý khởi tạo toàn bộ Data Warehouse"""
    
    def __init__(self):
        """Khởi tạo initializer"""
        # Khởi tạo các service
        self.initialization_service = InitializationService()
        self.data_view_service = DataViewService()
        self.schema_service = SchemaService()
        self.statistics_service = StatisticsService()
        self.analysis_service = AnalysisService()
        self.database_service = DatabaseService()
        self.query_service = QueryService()
    
    def show_menu(self):
        """Hiển thị menu chính"""
        print("\n" + "="*50)
        print("  DATA WAREHOUSE MANAGEMENT")
        print("="*50)
        print("\n[MENU] SERVICE MENU:")
        print("  [1] Khởi tạo Database")
        print("  [2] Xem số bản ghi từ tất cả bảng")
        print("  [3] Xem dữ liệu chi tiết từ một bảng")
        print("  [4] Xem schema của một bảng")
        print("  [5] Xem tất cả schema")
        print("  [6] Xem thống kê tổng hợp")
        print("  [7] Xem doanh thu theo khách hàng")
        print("  [8] Xem tồn kho theo cửa hàng")
        print("  [9] Thực thi câu lệnh SQL tùy chỉnh")
        print("  [10] Xóa Database")
        print("  [0] Thoát")
        print("\n" + "-"*50)
    
    def handle_view_table_data(self):
        """Xử lý lựa chọn xem dữ liệu chi tiết từ một bảng"""
        tables = get_all_tables()
        
        print("\n[LIST] Chọn bảng:")
        for i, table in enumerate(tables, 1):
            print(f"  [{i}] {table}")
        print(f"  [0] Quay lại menu chính")
        
        choice = input("\nNhập lựa chọn: ").strip()
        
        try:
            choice = int(choice)
            if choice == 0:
                return
            elif 1 <= choice <= len(tables):
                table_name = tables[choice - 1]
                limit = input("Số bản ghi cần hiển thị (mặc định 10): ").strip()
                limit = int(limit) if limit else 10
                self.data_view_service.show_table_data(table_name, limit)
            else:
                print("✗ Lựa chọn không hợp lệ")
        except ValueError:
            print("✗ Vui lòng nhập một số hợp lệ")
    
    def handle_view_table_schema(self):
        """Xử lý lựa chọn xem schema của một bảng"""
        tables = get_all_tables()
        
        print("\n[LIST] Chọn bảng:")
        for i, table in enumerate(tables, 1):
            print(f"  [{i}] {table}")
        print(f"  [0] Quay lại menu chính")
        
        choice = input("\nNhập lựa chọn: ").strip()
        
        try:
            choice = int(choice)
            if choice == 0:
                return
            elif 1 <= choice <= len(tables):
                table_name = tables[choice - 1]
                self.schema_service.show_table_schema(table_name)
            else:
                print("✗ Lựa chọn không hợp lệ")
        except ValueError:
            print("✗ Vui lòng nhập một số hợp lệ")
    
    def handle_custom_query(self):
        """Xử lý thực thi câu lệnh SQL tùy chỉnh"""
        print("\n[SQL] Nhập câu lệnh SQL (hoặc 'quit' để quay lại):")
        query = input().strip()
        
        if query.lower() != 'quit' and query:
            self.query_service.execute_custom_query(query)
    
    def run(self):
        """Chạy menu tương tác"""
        while True:
            self.show_menu()
            choice = input("Nhập lựa chọn: ").strip()
            
            try:
                choice = int(choice)
                
                if choice == 1:
                    print("\n[INIT] Đang khởi tạo Database...")
                    self.initialization_service.create_all_tables()
                
                elif choice == 2:
                    self.data_view_service.show_all_tables_count()
                
                elif choice == 3:
                    self.handle_view_table_data()
                
                elif choice == 4:
                    self.handle_view_table_schema()
                
                elif choice == 5:
                    self.schema_service.show_all_schemas()
                
                elif choice == 6:
                    self.statistics_service.get_summary_statistics()
                
                elif choice == 7:
                    self.analysis_service.get_sales_by_customer()
                
                elif choice == 8:
                    self.analysis_service.get_inventory_by_store()
                
                elif choice == 9:
                    self.handle_custom_query()
                
                elif choice == 10:
                    if self.database_service.delete_database():
                        print("✓ Database đã bị xóa")
                
                elif choice == 0:
                    print("\nTạm biệt!")
                    break
                
                else:
                    print("✗ Lựa chọn không hợp lệ. Vui lòng thử lại.")
            
            except ValueError:
                print("✗ Vui lòng nhập một số hợp lệ")
            except Exception as e:
                print(f"✗ Lỗi: {e}")


if __name__ == "__main__":
    dw = DataWarehouseInitializer()
    dw.run()
