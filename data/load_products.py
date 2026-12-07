import sqlite3
import pandas as pd


CSV_FILE = "data/products.csv"
DATABASE = "database/shopassist.db"


# ==========================================
# LOAD CSV
# ==========================================

df = pd.read_csv(CSV_FILE)

print("=" * 60)
print("LOADING SHOPASSIST PRODUCTS")
print("=" * 60)

print(f"CSV products found: {len(df)}")

print()
print("CSV columns:")
print(list(df.columns))


# ==========================================
# CONNECT TO SQLITE
# ==========================================

conn = sqlite3.connect(DATABASE)

conn.execute("PRAGMA foreign_keys = ON")

cursor = conn.cursor()


# ==========================================
# CLEAR OLD DATA
# ==========================================

cursor.execute("DELETE FROM cart")
cursor.execute("DELETE FROM order_items")
cursor.execute("DELETE FROM products")


# ==========================================
# INSERT PRODUCTS
# ==========================================

for _, row in df.iterrows():

    # image_url is optional because the generated
    # CSV may not contain this column.
    image_url = None

    if "image_url" in df.columns:
        if pd.notna(row["image_url"]):
            image_url = row["image_url"]

    cursor.execute("""
        INSERT INTO products (
            product_id,
            product_name,
            brand,
            category,
            description,
            price,
            discount,
            rating,
            stock,
            ram,
            storage,
            color,
            image_url
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        int(row["product_id"]),
        row["product_name"],
        row["brand"],
        row["category"],
        row["description"],
        float(row["price"]),
        float(row["discount"]),
        float(row["rating"]),
        int(row["stock"]),

        row["ram"] if pd.notna(row["ram"]) else None,

        row["storage"] if pd.notna(row["storage"]) else None,

        row["color"] if pd.notna(row["color"]) else None,

        image_url
    ))


# ==========================================
# COMMIT
# ==========================================

conn.commit()


# ==========================================
# VERIFY
# ==========================================

cursor.execute("SELECT COUNT(*) FROM products")

product_count = cursor.fetchone()[0]


# ==========================================
# SHOW SAMPLE PRODUCTS
# ==========================================

cursor.execute("""
    SELECT
        product_id,
        product_name,
        brand,
        category,
        price,
        rating
    FROM products
    ORDER BY product_id
    LIMIT 10
""")

sample_products = cursor.fetchall()


conn.close()


# ==========================================
# DISPLAY RESULTS
# ==========================================

print()

print("=" * 60)
print("PRODUCT IMPORT COMPLETED")
print("=" * 60)

print(f"Products loaded into SQLite: {product_count}")

print()

print("First 10 products:")

print("-" * 60)

for product in sample_products:

    print(
        f"ID: {product[0]} | "
        f"{product[1]} | "
        f"{product[2]} | "
        f"{product[3]} | "
        f"₹{product[4]:,.0f} | "
        f"⭐ {product[5]}"
    )

print("-" * 60)

print()
print("SQLite database updated successfully!")
print("=" * 60)