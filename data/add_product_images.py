import sqlite3
import os


# ============================================================
# DATABASE PATH
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

DATABASE = os.path.join(
    BASE_DIR,
    "database",
    "shopassist.db"
)


# ============================================================
# IMAGE URLS
# ============================================================

IMAGE_URLS = {

    "Smartphone":
        "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9",

    "Laptop":
        "https://images.unsplash.com/photo-1496181133206-80ce9b88a853",

    "Headphones":
        "https://images.unsplash.com/photo-1505740420928-5e560c06d30e",

    "Smartwatch":
        "https://images.unsplash.com/photo-1546868871-7041f2a55e12",

    "Tablet":
        "https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0",

    "Television":
        "https://images.unsplash.com/photo-1593359677879-a4bb92f829d1",

    "Camera":
        "https://images.unsplash.com/photo-1516035069371-29a1b244cc32",

    "Gaming":
        "https://images.unsplash.com/photo-1605901309584-818e25960a8f",

    "Accessories":
        "https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb",

    "Monitor":
        "https://images.unsplash.com/photo-1527443224154-c4a3942d3acf"
}


# ============================================================
# CONNECT DATABASE
# ============================================================

connection = sqlite3.connect(
    DATABASE
)

cursor = connection.cursor()


# ============================================================
# CHECK PRODUCTS
# ============================================================

cursor.execute(
    "SELECT product_id, category FROM products"
)

products = cursor.fetchall()


# ============================================================
# UPDATE IMAGE URL
# ============================================================

updated = 0

for product_id, category in products:

    image_url = IMAGE_URLS.get(
        category
    )

    if image_url:

        cursor.execute(
            """
            UPDATE products
            SET image_url = ?
            WHERE product_id = ?
            """,
            (
                image_url,
                product_id
            )
        )

        updated += 1


# ============================================================
# SAVE CHANGES
# ============================================================

connection.commit()

connection.close()


# ============================================================
# RESULT
# ============================================================

print(
    f"Updated image URLs for {updated} products."
)

print(
    "Product image update completed successfully!"
)