import pyodbc
from config import get_connection_string, DATABASE

# Connect and drop the tables
try:
    connection_string = get_connection_string()
    conn = pyodbc.connect(connection_string)
    cursor = conn.cursor()
    
    # Make sure we're in the right database
    db_name = DATABASE.get('database', 'DW')
    cursor.execute(f"USE {db_name}")
    conn.commit()
    
    # Drop tables in reverse order of foreign key dependencies
    tables_to_drop = ['DW.dbo.fact_sales', 'DW.dbo.fact_inventory', 'DW.dbo.dim_customer', 'DW.dbo.dim_store', 'DW.dbo.dim_time', 'DW.dbo.dim_product', 'DW.dbo.dim_location']
    
    for table in tables_to_drop:
        try:
            cursor.execute(f"DROP TABLE IF EXISTS {table}")
            conn.commit()
            print(f"✓ Dropped table {table}")
        except Exception as e:
            print(f"✗ Could not drop {table}: {e}")
    
    conn.close()
    print("\n✓ Tables cleaned up successfully")
except Exception as e:
    print(f"✗ Error: {e}")
