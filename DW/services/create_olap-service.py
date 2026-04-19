"""
CreateOlapService - Khởi tạo OLAP Data Cubes
Tạo các bảng OLAP dựa vào folder OLAP với database OLAP
"""

import time
import re
from pathlib import Path
from typing import List, Dict
from config import DATABASE
from .base_service import BaseService


class CreateOlapRequest:
    """Request object cho CreateOlapService"""
    def __init__(self, olap_folder: str = None):
        self.olap_folder = olap_folder or self._get_default_olap_folder()
        self.include_sales = True
        self.include_inventory = True
    
    def _get_default_olap_folder(self) -> str:
        """Lấy đường dẫn mặc định đến folder OLAP"""
        base_dir = Path(__file__).parent.parent.parent.absolute()
        return str(base_dir / "OLAP")


class CreateOlapResponse:
    """Response object từ CreateOlapService"""
    def __init__(self):
        self.success = False
        self.message = ""
        self.tables_created: List[str] = []
        self.errors: List[str] = []
        self.execution_time = 0
    
    def add_table(self, table_name: str):
        """Thêm tên bảng đã được tạo"""
        self.tables_created.append(table_name)
    
    def add_error(self, error: str):
        """Thêm lỗi"""
        self.errors.append(error)


class CreateOlapService(BaseService):
    """Service khởi tạo OLAP Data Cubes"""
    
    def __init__(self, request: CreateOlapRequest = None):
        """
        Khởi tạo CreateOlapService
        
        Args:
            request: CreateOlapRequest object
        """
        olap_database = DATABASE.get('database_olap', 'OLAP')
        super().__init__(olap_database)
        self.request = request or CreateOlapRequest()
        self.response = CreateOlapResponse()
    
    def execute(self) -> CreateOlapResponse:
        """
        Thực thi việc tạo các OLAP data cubes
        
        Returns:
            CreateOlapResponse: Kết quả thực thi
        """
        start_time = time.time()
        
        try:
            # Kết nối đến database OLAP
            if not self.connect():
                self.response.message = "Không thể kết nối đến SQL Server OLAP"
                self.response.success = False
                return self.response
            
            print(f"\n{'='*60}")
            print("  KHỞI TẠO OLAP DATA CUBES")
            print(f"{'='*60}\n")
            
            # Xử lý các thư mục OLAP
            self._process_olap_cubes()
            
            # Thiết lập trạng thái kết quả
            self.response.success = len(self.response.errors) == 0
            
            if self.response.success:
                self.response.message = f"✓ Khởi tạo OLAP thành công! Đã tạo {len(self.response.tables_created)} bảng"
                print(f"\n✓ Khởi tạo OLAP thành công!")
                print(f"  Tổng bảng được tạo: {len(self.response.tables_created)}")
            else:
                self.response.message = f"⚠ Khởi tạo OLAP hoàn tất với {len(self.response.errors)} lỗi"
                print(f"\n⚠ Khởi tạo OLAP hoàn tất với {len(self.response.errors)} lỗi")
            
            # Hiển thị thông tin bảng đã tạo
            if self.response.tables_created:
                print(f"\n{'='*60}")
                print("  BẢNG ĐÃ TẠO")
                print(f"{'='*60}")
                for table in self.response.tables_created:
                    print(f"  ✓ {table}")
            
            # Hiển thị lỗi nếu có
            if self.response.errors:
                print(f"\n{'='*60}")
                print("  CÁC LỖI GẶP PHẢ")
                print(f"{'='*60}")
                for error in self.response.errors:
                    print(f"  ✗ {error}")
            
        except Exception as e:
            self.response.message = f"Lỗi không mong muốn: {e}"
            self.response.add_error(str(e))
            self.response.success = False
            print(f"\n✗ Lỗi không mong muốn: {e}")
        
        finally:
            self.disconnect()
            self.response.execution_time = time.time() - start_time
            print(f"\nThời gian thực thi: {self.response.execution_time:.2f}s\n")
        
        return self.response
    
    def _process_olap_cubes(self):
        """Xử lý các thư mục OLAP cubes"""
        olap_path = Path(self.request.olap_folder)
        
        if not olap_path.exists():
            error_msg = f"Folder OLAP không tồn tại: {olap_path}"
            self.response.add_error(error_msg)
            print(f"✗ {error_msg}")
            return
        
        # Xử lý Sales Data Cubes
        if self.request.include_sales:
            print("=== Sales Data Cubes ===\n")
            sales_path = olap_path / "sales_data_cubes"
            self._process_cube_folder(sales_path, "sales")
        
        # Xử lý Inventory Data Cubes
        if self.request.include_inventory:
            print("\n=== Inventory Data Cubes ===\n")
            inventory_path = olap_path / "inventories_data_cubes"
            self._process_cube_folder(inventory_path, "inventory")
    
    def _process_cube_folder(self, folder_path: Path, cube_type: str):
        """
        Xử lý một thư mục cube
        
        Args:
            folder_path: Đường dẫn đến thư mục
            cube_type: Loại cube (sales hoặc inventory)
        """
        if not folder_path.exists():
            error_msg = f"Folder {cube_type} không tồn tại: {folder_path}"
            self.response.add_error(error_msg)
            print(f"✗ {error_msg}")
            return
        
        # Tìm tất cả file SQL, Base.sql sẽ được xử lý cuối cùng
        sql_files = sorted(folder_path.glob("*.sql"))
        base_file = folder_path / "Base.sql"
        
        # Đảo thứ tự nếu Base.sql không phải là file đầu tiên
        if base_file in sql_files:
            sql_files.remove(base_file)
            sql_files.insert(0, base_file)  # Base.sql sẽ được chạy đầu tiên
        
        for sql_file in sql_files:
            self._execute_sql_file(sql_file, cube_type)
    
    def _execute_sql_file(self, file_path: Path, cube_type: str):
        """
        Thực thi một file SQL
        
        Args:
            file_path: Đường dẫn đến file SQL
            cube_type: Loại cube
        """
        try:
            print(f"  Đang xử lý: {file_path.name}...", end=" ")
            
            # Đọc nội dung file SQL
            with open(file_path, 'r', encoding='utf-8') as f:
                sql_content = f.read()
            
            # Tách các câu lệnh (split by GO)
            statements = sql_content.split('GO')
            
            # Thực thi từng câu lệnh
            for statement in statements:
                statement = statement.strip()
                if statement:
                    try:
                        self.cursor.execute(statement)
                        self.conn.commit()
                    except Exception as e:
                        self.conn.rollback()
                        raise e
            
            # Tìm tên bảng được tạo từ file SQL
            table_name = self._extract_table_name(sql_content, file_path.name)
            if table_name:
                self.response.add_table(table_name)
            
            print("✓")
            
        except Exception as e:
            error_msg = f"Lỗi khi xử lý {file_path.name}: {e}"
            self.response.add_error(error_msg)
            print(f"✗\n    {error_msg}")
    
    def _extract_table_name(self, sql_content: str, filename: str) -> str:
        # Tìm "INTO dbo.TableName"
        match = re.search(r'INTO\s+dbo\.(\w+)', sql_content, re.IGNORECASE)
        if match:
            return f"dbo.{match.group(1)}"
        
        # Fallback: tạo tên từ filename
        base_name = filename.replace('.sql', '')
        if base_name.lower() != 'base':
            return f"dbo.{base_name}"
        
        return None