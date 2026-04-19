import pyodbc

# Connect to master database to create our database
try:
    conn = pyodbc.connect(
        'Driver={SQL Server};Server=localhost,1433;Database=master;UID=sa;PWD=Dungcony04@;'
    )
    cursor = conn.cursor()
    
    # Check if database exists
    cursor.execute("SELECT name FROM sys.databases WHERE name='DW'")
    if cursor.fetchone():
        print("✓ Database 'DW' already exists")
    else:
        # Create database
        cursor.execute("CREATE DATABASE DW")
        conn.commit()
        print("✓ Database 'DW' created successfully")
    
    conn.close()
except Exception as e:
    print(f"✗ Error: {e}")
