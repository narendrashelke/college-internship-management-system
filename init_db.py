import sqlite3
import os

# Connect to SQLite database (this creates it if it doesn't exist)
db_path = 'internship_system.db'
schema_path = 'sqlite_schema.sql'

print(f"Initializing database at: {os.path.abspath(db_path)}")

# Read the schema file
with open(schema_path, 'r') as file:
    schema_sql = file.read()

# Execute the schema script
try:
    with sqlite3.connect(db_path) as conn:
        # Enable foreign key support in SQLite
        conn.execute("PRAGMA foreign_keys = ON;")
        
        # Execute the script
        conn.executescript(schema_sql)
        print("Database schema loaded successfully!")
        
        # Verify tables were created
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print("\nCreated Tables:")
        for table in tables:
            print(f"- {table[0]}")
            
except sqlite3.Error as e:
    print(f"An error occurred: {e}")
