"""
Base Service - Lớp cơ sở cho tất cả các service
Cung cấp kết nối database và các tiện ích chung
"""

import pyodbc
from config import get_connection_string, DATABASE


class BaseService:
    """Base class cho tất cả các service"""
    
    def __init__(self):
        """Khởi tạo base service"""
        self.conn = None
        self.cursor = None
    
    def connect(self):
        """
        Kết nối tới SQL Server database
        
        Returns:
            True nếu kết nối thành công, False nếu không
        """
        try:
            connection_string = get_connection_string()
            self.conn = pyodbc.connect(connection_string)
            self.cursor = self.conn.cursor()
            
            # Ensure we're in the correct database
            db_name = DATABASE.get('database', 'DW')
            self.cursor.execute(f"USE {db_name}")
            self.conn.commit()
            
            print(f"✓ Kết nối SQL Server thành công")
            return True
        except pyodbc.Error as e:
            print(f"✗ Lỗi kết nối SQL Server: {e}")
            return False
    
    def disconnect(self):
        """Ngắt kết nối database"""
        if self.conn:
            try:
                self.conn.close()
            except pyodbc.Error as e:
                print(f"✗ Lỗi ngắt kết nối: {e}")
