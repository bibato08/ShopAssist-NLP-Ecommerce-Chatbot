import sqlite3

DATABASE = "database/shopassist.db"

conn = sqlite3.connect(DATABASE)
cursor = conn.cursor()

# Total products
cursor.execute("SELECT COUNT(*) FROM products")
total = cursor.fetchone()[0]

print("=" * 50)
print("SHOPASSIST SQLITE DATABASE")
print("=" * 50)

print(f"\nTotal products: {total}")

# Categories
cursor.execute("""
    SELECT category, COUNT(*)
    FROM products
    GROUP BY category
    ORDER BY category
""")

print("\nProducts by category:")

for category, count in cursor.fetchall():
    print(f"{category}: {count}")

# Sample products
cursor.execute("""
    SELECT product_id, product_name, brand, category, price, rating
    FROM products
    LIMIT 10
""")

print("\nFirst 10 products:")

for product in cursor.fetchall():
    print(product)

conn.close()