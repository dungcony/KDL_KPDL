"""
Databases Package
Cung cấp các lớp cơ sở và hàm kết nối database
"""

from .base import DatabaseBase
from .connect import connect, disconnect, get_connection_string


__all__ = [
    'DatabaseBase',
    'connect',
    'disconnect',
    'get_connection_string',
]
