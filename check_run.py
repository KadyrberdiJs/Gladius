import os
import psycopg
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

dbname = os.getenv('DB_NAME')
user = os.getenv('DB_USER')
password = os.getenv('DB_PASSWORD')
host = os.getenv('DB_HOST')
port = os.getenv('DB_PORT', '5432')

print(f"Connecting to {dbname} at {host}:{port} as {user}...")

try:
    # Try connecting without any specific options first
    conn = psycopg.connect(
        dbname=dbname,
        user=user,
        password=password,
        host=host,
        port=port,
        autocommit=True
    )
    
    print("\n✅ Connection Successful!")
    
    cur = conn.cursor()
    
    # Check current search path
    cur.execute("SHOW search_path;")
    print(f"Current default search_path: {cur.fetchone()[0]}")
    
    # List all schemas
    print("\nAvailable Schemas:")
    cur.execute("SELECT nspname FROM pg_namespace;")
    schemas = [row[0] for row in cur.fetchall()]
    for s in schemas:
        print(f" - {s}")
        
    # Check permissions
    print("\nChecking permissions:")
    for schema in schemas:
        try:
            # Try to create a dummy table to test write permissions
            test_table = f"{schema}.test_connection_table"
            cur.execute(f"CREATE TABLE {test_table} (id serial PRIMARY KEY);")
            print(f" - ✅ Can create tables in schema '{schema}'")
            cur.execute(f"DROP TABLE {test_table};")
        except Exception as e:
            print(f" - ❌ Cannot create tables in schema '{schema}': {e}")
            
    conn.close()

except Exception as e:
    print(f"\n❌ Connection Failed: {e}")
