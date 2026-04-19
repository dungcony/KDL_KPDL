"""
Fact Tables Package
"""

from .fact_sales import FactSales
from .fact_inventory import FactInventory

__all__ = [
    'FactSales',
    'FactInventory',
]