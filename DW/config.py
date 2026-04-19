"""
Cấu hình cho Data Warehouse
"""

import os
from pathlib import Path

# Đường dẫn cơ sở
BASE_DIR = Path(__file__).parent.absolute()

# Cấu hình Database - SQL Server
DATABASE= {
    'type': 'sqlserver',
    'server': 'localhost,1433',
    'database_dw': 'DW',
    'database_olap': 'OLAP',
    'username': 'sa',
    'password': 'Dungcony04@',
    'driver': 'SQL Server'
}


# Cấu hình Display
DISPLAY = {
    'default_limit': 10,
    'max_limit': 100,
}

# Cấu hình Log
LOG = {
    'level': 'INFO',
    'format': '[%(asctime)s] %(levelname)s: %(message)s'
}

# Loại khách hàng hợp lệ
CUSTOMER_TYPES = [
    'tourist',
    'postal',
    'tourist_postal'
]

# Danh sách các bảng
TABLES = {
    'dimension': [
        'dim_time',
        'dim_location',
        'dim_product',
        'dim_customer',
        'dim_store'
    ],
    'fact': [
        'fact_sales',
        'fact_inventory'
    ]
}

def get_connection_string():
    """Lấy connection string cho SQL Server"""
    driver = DATABASE.get('driver', 'ODBC Driver 17 for SQL Server')
    server = DATABASE['server']
    database = DATABASE['database']
    username = DATABASE['username']
    password = DATABASE['password']
    
    return f"Driver={{{driver}}};Server={server};Database={database};UID={username};PWD={password};"

def get_all_tables():
    """Lấy danh sách tất cả các bảng"""
    return TABLES['dimension'] + TABLES['fact']
