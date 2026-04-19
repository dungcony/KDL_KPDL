"""
Database Service - Quản lý Database
Cung cấp các dịch vụ: xóa database, backup, v.v.
"""

import os
from .base_service import BaseService


class DatabaseService(BaseService):
    """Quản lý các service cơ sở dữ liệu"""
    
    def delete_database(self) -> bool:
        """
        Xóa database (có xác nhận từ người dùng)
        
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
    
    def get_database_info(self):
        """
        Lấy thông tin về database
        
        Returns:
            Thông tin về database
        """
        if not os.path.exists(self.db_path):
            print(f"✗ Database không tồn tại: {self.db_path}")
            return None
        
        try:
            size = os.path.getsize(self.db_path)
            size_mb = size / (1024 * 1024)
            
            print("\n=== Thông tin Database ===\n")
            print(f"  Đường dẫn: {self.db_path}")
            print(f"  Kích thước: {size_mb:.2f} MB")
            print(f"  Tồn tại: Có")
            
            return {
                'path': self.db_path,
                'size': size,
                'size_mb': size_mb
            }
        except Exception as e:
            print(f"✗ Lỗi: {e}")
            return None
