
import pyodbc

conn = pyodbc.connect(
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=(localdb)\\MSSQLLocalDB;"
    "DATABASE=master;"
    "Trusted_Connection=yes;"
    "Encrypt=yes;"
    "TrustServerCertificate=yes;",
    autocommit=True
)

cursor = conn.cursor()

cursor.execute("""
IF DB_ID('KanbanDB') IS NULL
    CREATE DATABASE KanbanDB
""")

print("KanbanDB created successfully!")

conn.close()
