import os
import django
from django.conf import settings

# Configure Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myApp.settings')
django.setup()

from django.db import connection

def check_task_table():
    with connection.cursor() as cursor:
        cursor.execute("SHOW TABLES LIKE '%task%'")
        tables = cursor.fetchall()
        print("Tables containing 'task':")
        for table in tables:
            print(f"  {table[0]}")
        
        if tables:
            table_name = tables[0][0]
            print(f"\nSchema for {table_name}:")
            cursor.execute(f"DESCRIBE {table_name}")
            columns = cursor.fetchall()
            for column in columns:
                print(f"  {column[0]}: {column[1]} {column[2]} {column[3]} {column[4]}")
            
            print(f"\nCurrent status values in {table_name}:")
            cursor.execute(f"SELECT DISTINCT status FROM {table_name}")
            status_values = cursor.fetchall()
            for status in status_values:
                print(f"  '{status[0]}'")

if __name__ == "__main__":
    check_task_table()
