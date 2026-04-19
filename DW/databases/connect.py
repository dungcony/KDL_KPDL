"""
Database Connection Module
Cung cấp các hàm kết nối đến SQL Server
"""

import pyodbc
from config import DATABASE


def connect(database: str = None):
    try:
        # Lấy thông tin kết nối từ config
        server = DATABASE.get('server', 'localhost,1433')
        username = DATABASE.get('username', 'sa')
        password = DATABASE.get('password', '')
        driver = DATABASE.get('driver', 'SQL Server')
        
        # Nếu không truyền database, sử dụng DW mặc định
        if database is None:
            database = DATABASE.get('database_dw', 'DW')
        
        # Tạo connection string
        connection_string = (
            f'Driver={{{driver}}};'
            f'Server={server};'
            f'Database={database};'
            f'UID={username};'
            f'PWD={password};'
        )
        
        # Kết nối
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()
        
        print(f"✓ Kết nối SQL Server thành công - Database: {database}")
        return conn, cursor
        
    except pyodbc.Error as e:
        print(f"✗ Lỗi kết nối SQL Server: {e}")
        return None, None
    except Exception as e:
        print(f"✗ Lỗi không mong muốn: {e}")
        return None, None


def disconnect(conn):
    if conn:
        try:
            conn.close()
            print("✓ Đã ngắt kết nối SQL Server")
            return True
        except pyodbc.Error as e:
            print(f"✗ Lỗi ngắt kết nối: {e}")
            return False
    return False


def get_connection_string(database: str = None) -> str:
    server = DATABASE.get('server', 'localhost,1433')
    username = DATABASE.get('username', 'sa')
    password = DATABASE.get('password', '')
    driver = DATABASE.get('driver', 'SQL Server')
    
    if database is None:
        database = DATABASE.get('database_dw', 'DW')
    
    return (
        f'Driver={{{driver}}};'
        f'Server={server};'
        f'Database={database};'
        f'UID={username};'
        f'PWD={password};'
    )
