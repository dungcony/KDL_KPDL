#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script chính khởi tạo Data Warehouse
Menu tương tác để lựa chọn các service
"""

from services import (
    CreateDWService,
    DataViewService,
)

# Import CreateOlapService từ module có tên chứa dấu '-'
import importlib
_create_olap_module = importlib.import_module('services.create_olap-service')
CreateOlapService = _create_olap_module.CreateOlapService
CreateOlapRequest = _create_olap_module.CreateOlapRequest


class DataWarehouseInitializer:
    """Quản lý khởi tạo toàn bộ Data Warehouse"""
    
    def __init__(self):
        """Khởi tạo initializer"""
        # Khởi tạo các service
        self.dw_service = CreateDWService()
        self.data_view_service = DataViewService()
        self.olap_service = None  # Sẽ được khởi tạo khi cần
    
    def show_main_menu(self):
        """Hiển thị menu chính"""
        print("\n" + "="*60)
        print("  DATA WAREHOUSE & OLAP MANAGEMENT SYSTEM")
        print("="*60)
        print("\n[MAIN MENU] Chọn service:")
        print("  [1] Data Warehouse (DW)")
        print("  [2] OLAP Cubes")
        print("  [3] Data View")
        print("  [0] Thoát")
        print("\n" + "-"*60)
    
    def show_dw_menu(self):
        """Hiển thị menu Data Warehouse"""
        print("\n" + "="*60)
        print("  DATA WAREHOUSE SERVICE")
        print("="*60)
        print("\n[DW MENU]:")
        print("  [1] Khởi tạo tất cả bảng (Dimensions + Facts)")
        print("  [2] Xem tóm tắt schema")
        print("  [0] Quay lại menu chính")
        print("\n" + "-"*60)
    
    def show_olap_menu(self):
        """Hiển thị menu OLAP"""
        print("\n" + "="*60)
        print("  OLAP SERVICE")
        print("="*60)
        print("\n[OLAP MENU]:")
        print("  [1] Khởi tạo OLAP Data Cubes")
        print("  [2] Khởi tạo chỉ Sales Cubes")
        print("  [3] Khởi tạo chỉ Inventory Cubes")
        print("  [0] Quay lại menu chính")
        print("\n" + "-"*60)
    
    def show_view_menu(self):
        """Hiển thị menu Data View"""
        print("\n" + "="*60)
        print("  DATA VIEW SERVICE")
        print("="*60)
        print("\n[VIEW MENU]:")
        print("  [1] Xem số bản ghi từ tất cả bảng")
        print("  [2] Xem dữ liệu từ các bảng OLAP Cubes, Dimensions, Facts")
        print("  [0] Quay lại menu chính")
        print("\n" + "-"*60)
    
    def handle_dw_service(self):
        """Xử lý Data Warehouse Service"""
        while True:
            self.show_dw_menu()
            choice = input("Nhập lựa chọn: ").strip()
            
            try:
                choice = int(choice)
                
                if choice == 1:
                    print("\n[INIT] Đang khởi tạo Database DW...")
                    self.dw_service.create_all_tables()
                
                elif choice == 0:
                    return
                
                else:
                    print("✗ Lựa chọn không hợp lệ")
            
            except ValueError:
                print("✗ Vui lòng nhập một số hợp lệ")
            except Exception as e:
                print(f"✗ Lỗi: {e}")
    
    def handle_olap_service(self):
        """Xử lý OLAP Service"""
        while True:
            self.show_olap_menu()
            choice = input("Nhập lựa chọn: ").strip()
            
            try:
                choice = int(choice)
                
                if choice == 1:
                    print("\n[OLAP] Đang khởi tạo tất cả OLAP Data Cubes...")
                    request = CreateOlapRequest()
                    request.include_sales = True
                    request.include_inventory = True
                    service = CreateOlapService(request)
                    response = service.execute()
                
                elif choice == 2:
                    print("\n[OLAP] Đang khởi tạo Sales Data Cubes...")
                    request = CreateOlapRequest()
                    request.include_sales = True
                    request.include_inventory = False
                    service = CreateOlapService(request)
                    response = service.execute()
                
                elif choice == 3:
                    print("\n[OLAP] Đang khởi tạo Inventory Data Cubes...")
                    request = CreateOlapRequest()
                    request.include_sales = False
                    request.include_inventory = True
                    service = CreateOlapService(request)
                    response = service.execute()
                
                elif choice == 0:
                    return
                
                else:
                    print("✗ Lựa chọn không hợp lệ")
            
            except ValueError:
                print("✗ Vui lòng nhập một số hợp lệ")
            except Exception as e:
                print(f"✗ Lỗi: {e}")
    
    def handle_view_service(self):
        """Xử lý Data View Service"""
        while True:
            self.show_view_menu()
            choice = input("Nhập lựa chọn: ").strip()
            
            try:
                choice = int(choice)
                
                if choice == 1:
                    self.data_view_service.show_all_tables_count()
                
                elif choice == 2:
                    self.handle_view_olap_cubes()
                
                elif choice == 0:
                    return
                
                else:
                    print("✗ Lựa chọn không hợp lệ")
            
            except ValueError:
                print("✗ Vui lòng nhập một số hợp lệ")
            except Exception as e:
                print(f"✗ Lỗi: {e}")
    
    def handle_view_olap_cubes(self):
        """Xử lý lựa chọn xem OLAP Cubes"""
        # Lấy tất cả các bảng OLAP
        olap_service = DataViewService('OLAP')
        all_views = olap_service.get_all_olap_tables('OLAP')
        
        # Chuẩn bị dữ liệu hiển thị
        sales_tables = all_views.get('sales', [])
        inventory_tables = all_views.get('inventory', [])
        dimensions = all_views.get('dimensions', [])
        facts = all_views.get('facts', [])
        all_tables = all_views.get('all', [])
        
        if not all_tables:
            print("✗ Không thể lấy danh sách bảng OLAP")
            return
        
        # Hiển thị menu
        print("\n" + "="*80)
        print(f"  DANH SÁCH CÁC BẢN XEM DỮ LIỆU ({len(all_tables)} bảng)")
        print("="*80)
        
        choice_map = {}  # Map từ number -> table_name
        counter = 1
        
        # Sales Cubes
        if sales_tables:
            print(f"\n[SALES CUBES] ({len(sales_tables)} bảng)")
            for table_name, description in sales_tables:
                print(f"  [{counter:3d}] {table_name:<40} → {description}")
                choice_map[counter] = ('OLAP', table_name)
                counter += 1
        
        # Inventory Cubes
        if inventory_tables:
            print(f"\n[INVENTORY CUBES] ({len(inventory_tables)} bảng)")
            for table_name, description in inventory_tables:
                print(f"  [{counter:3d}] {table_name:<40} → {description}")
                choice_map[counter] = ('OLAP', table_name)
                counter += 1
        
        # Dimensions
        if dimensions:
            print(f"\n[DIMENSIONS] ({len(dimensions)} bảng)")
            for table_name, description in dimensions:
                print(f"  [{counter:3d}] DW.dbo.{table_name:<35} → {description}")
                choice_map[counter] = ('DW', table_name)
                counter += 1
        
        # Facts
        if facts:
            print(f"\n[FACTS] ({len(facts)} bảng)")
            for table_name, description in facts:
                print(f"  [{counter:3d}] DW.dbo.{table_name:<38} → {description}")
                choice_map[counter] = ('DW', table_name)
                counter += 1
        
        print(f"\n  [0] Quay lại")
        
        choice = input("\nNhập lựa chọn: ").strip()
        
        try:
            choice = int(choice)
            if choice == 0:
                return
            elif choice in choice_map:
                db, table_name = choice_map[choice]
                
                # Xác định bảng đầy đủ
                if db == 'OLAP':
                    full_table_name = f"dbo.{table_name}"
                else:
                    full_table_name = f"DW.dbo.{table_name}"
                
                # Hỏi số lượng bản ghi
                limit = input("Số bản ghi cần hiển thị (mặc định 10): ").strip()
                limit = int(limit) if limit else 10
                
                # Xác định service và kết nối đến database đúng
                if db == 'OLAP':
                    view_service = DataViewService('OLAP')
                else:
                    view_service = DataViewService('DW')
                
                view_service._view_table_data(full_table_name, limit)
            else:
                print("✗ Lựa chọn không hợp lệ")
        except ValueError:
            print("✗ Vui lòng nhập một số hợp lệ")
        except Exception as e:
            print(f"✗ Lỗi: {e}")
    
    def run(self):
        """Chạy menu tương tác chính"""
        while True:
            self.show_main_menu()
            choice = input("Nhập lựa chọn: ").strip()
            
            try:
                choice = int(choice)
                
                if choice == 1:
                    self.handle_dw_service()
                
                elif choice == 2:
                    self.handle_olap_service()
                
                elif choice == 3:
                    self.handle_view_service()
                
                elif choice == 0:
                    print("\nCảm ơn bạn đã sử dụng hệ thống. Tạm biệt!")
                    break
                
                else:
                    print("✗ Lựa chọn không hợp lệ. Vui lòng thử lại.")
            
            except ValueError:
                print("✗ Vui lòng nhập một số hợp lệ")
            except Exception as e:
                print(f"✗ Lỗi: {e}")


if __name__ == "__main__":
    initializer = DataWarehouseInitializer()
    initializer.run()
