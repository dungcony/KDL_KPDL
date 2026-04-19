"""
Base class cho Data Warehouse initialization
"""

import pyodbc
from typing import Tuple


class DatabaseBase:
    """Base class cho các bảng trong Data Warehouse"""
    
    def __init__(self, cursor, conn):
        """
        Khởi tạo base class
        
        Args:
            cursor: pyodbc cursor
            conn: pyodbc connection
        """
        self.cursor = cursor
        self.conn = conn
    
    def execute_query(self, query: str, params: Tuple = None):
        """
        Thực thi câu lệnh SQL
        
        Args:
            query: Câu lệnh SQL
            params: Tham số cho câu lệnh SQL
        """
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            self.conn.commit()
        except pyodbc.Error as e:
            print(f"✗ Lỗi: {e}")
            self.conn.rollback()
    
    def create_table(self):
        """Tạo bảng (cần implement trong subclass)"""
        raise NotImplementedError("Subclass phải implement create_table()")
    
    def insert_sample_data(self):
        """Chèn dữ liệu mẫu (cần implement trong subclass)"""
        raise NotImplementedError("Subclass phải implement insert_sample_data()")
    
    def create_indexes(self):
        """Tạo chỉ mục (optional)"""
        pass
