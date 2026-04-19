"""
Base Service - Lớp cơ sở cho tất cả các service
Cung cấp kết nối database và các tiện ích chung
"""

from databases.connect import connect, disconnect


class BaseService:
    """Base class cho tất cả các service"""
    
    def __init__(self, database: str = None):
        """
        Khởi tạo base service
        
        Args:
            database (str): Tên database muốn kết nối. Nếu None, sử dụng DW mặc định
        """
        self.conn = None
        self.cursor = None
        self.database = database or 'DW'
    
    def connect(self):
        """
        Kết nối tới SQL Server database
        
        Returns:
            True nếu kết nối thành công, False nếu không
        """
        self.conn, self.cursor = connect(self.database)
        return self.conn is not None
    
    def disconnect(self):
        """Ngắt kết nối database"""
        if self.conn:
            disconnect(self.conn)
