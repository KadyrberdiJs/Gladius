import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

# Get DB config
dbname = os.getenv('DB_NAME')
user = os.getenv('DB_USER')
password = os.getenv('DB_PASSWORD')
host = os.getenv('DB_HOST')
port = os.getenv('DB_PORT', '5432')

conn = psycopg.connect(
    dbname=dbname,
    user=user,
    password=password,
    host=host,
    port=port,
    autocommit=True
)

cur = conn.cursor()
schema_name = user # Use the username as the schema name

print(f"Attempting to create schema '{schema_name}'...")

try:
    cur.execute(f"CREATE SCHEMA IF NOT EXISTS \"{schema_name}\";")
    print(f"✅ Schema '{schema_name}' created successfully (or already exists)!")
    
    # Verify we can write to it
    cur.execute(f"CREATE TABLE \"{schema_name}\".test_table (id serial PRIMARY KEY);")
    print(f"✅ Write permission verified! Table created.")
    cur.execute(f"DROP TABLE \"{schema_name}\".test_table;")
    print("✅ Cleaned up test table.")
    
except Exception as e:
    print(f"❌ Failed: {e}")

conn.close()
