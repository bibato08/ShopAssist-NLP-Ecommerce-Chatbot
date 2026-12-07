import sqlite3

DATABASE = "database/shopassist.db"

conn = sqlite3.connect(DATABASE)
cursor = conn.cursor()

cursor.execute("""
SELECT name
FROM sqlite_master
WHERE type = 'table'
ORDER BY name
""")

tables = cursor.fetchall()

print("Tables in ShopAssist database:")

for table in tables:
    print("-", table[0])

conn.close()