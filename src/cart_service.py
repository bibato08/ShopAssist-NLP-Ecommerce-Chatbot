import sqlite3


DATABASE = "database/shopassist.db"


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():

    conn = sqlite3.connect(DATABASE)

    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# ============================================================
# ADD PRODUCT TO CART
# ============================================================

def add_to_cart(user_id, product_id, quantity=1):

    conn = get_connection()

    cursor = conn.cursor()

    # Check product
    cursor.execute("""
        SELECT product_id, product_name, price, stock
        FROM products
        WHERE product_id = ?
    """, (product_id,))

    product = cursor.fetchone()

    if product is None:

        conn.close()

        return {
            "success": False,
            "message": "Product not found."
        }

    product_id_db, product_name, price, stock = product

    # Check stock
    if stock <= 0:

        conn.close()

        return {
            "success": False,
            "message": f"{product_name} is currently out of stock."
        }

    # Check requested quantity
    if quantity > stock:

        conn.close()

        return {
            "success": False,
            "message": (
                f"Only {stock} units of {product_name} "
                f"are available."
            )
        }

    # Check whether product already exists in cart
    cursor.execute("""
        SELECT cart_id, quantity
        FROM cart
        WHERE user_id = ?
        AND product_id = ?
    """, (user_id, product_id))

    existing = cursor.fetchone()

    if existing:

        cart_id, old_quantity = existing

        new_quantity = old_quantity + quantity

        if new_quantity > stock:

            conn.close()

            return {
                "success": False,
                "message": (
                    f"Only {stock} units of {product_name} "
                    f"are available."
                )
            }

        cursor.execute("""
            UPDATE cart
            SET quantity = ?
            WHERE cart_id = ?
        """, (new_quantity, cart_id))

        final_quantity = new_quantity

    else:

        cursor.execute("""
            INSERT INTO cart (
                user_id,
                product_id,
                quantity
            )
            VALUES (?, ?, ?)
        """, (
            user_id,
            product_id,
            quantity
        ))

        final_quantity = quantity

    conn.commit()

    conn.close()

    return {
        "success": True,
        "message": f"{product_name} added to cart.",
        "product_id": product_id,
        "product_name": product_name,
        "quantity": final_quantity,
        "price": price
    }


# ============================================================
# VIEW CART
# ============================================================

def get_cart(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            cart.product_id,
            products.product_name,
            products.brand,
            products.price,
            products.discount,
            products.rating,
            cart.quantity,
            products.price * cart.quantity AS subtotal
        FROM cart
        JOIN products
            ON cart.product_id = products.product_id
        WHERE cart.user_id = ?
        ORDER BY cart.cart_id
    """, (user_id,))

    items = cursor.fetchall()

    conn.close()

    cart_items = []

    for item in items:

        cart_items.append({
            "product_id": item[0],
            "product_name": item[1],
            "brand": item[2],
            "price": item[3],
            "discount": item[4],
            "rating": item[5],
            "quantity": item[6],
            "subtotal": item[7]
        })

    return cart_items


# ============================================================
# CART TOTAL
# ============================================================

def get_cart_total(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COALESCE(
                SUM(products.price * cart.quantity),
                0
            )
        FROM cart
        JOIN products
            ON cart.product_id = products.product_id
        WHERE cart.user_id = ?
    """, (user_id,))

    total = cursor.fetchone()[0]

    conn.close()

    return total


# ============================================================
# REMOVE PRODUCT FROM CART
# ============================================================

def remove_from_cart(user_id, product_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT products.product_name
        FROM cart
        JOIN products
            ON cart.product_id = products.product_id
        WHERE cart.user_id = ?
        AND cart.product_id = ?
    """, (user_id, product_id))

    product = cursor.fetchone()

    if product is None:

        conn.close()

        return {
            "success": False,
            "message": "Product is not in your cart."
        }

    product_name = product[0]

    cursor.execute("""
        DELETE FROM cart
        WHERE user_id = ?
        AND product_id = ?
    """, (user_id, product_id))

    conn.commit()

    conn.close()

    return {
        "success": True,
        "message": f"{product_name} removed from your cart."
    }


# ============================================================
# CLEAR CART
# ============================================================

def clear_cart(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM cart
        WHERE user_id = ?
    """, (user_id,))

    conn.commit()

    conn.close()

    return {
        "success": True,
        "message": "Cart cleared successfully."
    }


# ============================================================
# DISPLAY CART
# ============================================================

def display_cart(user_id):

    items = get_cart(user_id)

    if not items:

        print("\nYour cart is empty.")

        return

    print()
    print("=" * 70)
    print("SHOPASSIST CART")
    print("=" * 70)

    total = 0

    for item in items:

        print()
        print(f"Product  : {item['product_name']}")
        print(f"Brand    : {item['brand']}")
        print(f"Price    : ₹{item['price']:,.2f}")
        print(f"Quantity : {item['quantity']}")
        print(f"Subtotal: ₹{item['subtotal']:,.2f}")

        print("-" * 70)

        total += item["subtotal"]

    print(f"TOTAL: ₹{total:,.2f}")

    print("=" * 70)


# ============================================================
# TEST CART SERVICE
# ============================================================

if __name__ == "__main__":

    print("=" * 70)
    print("SHOPASSIST CART SERVICE TEST")
    print("=" * 70)

    # Test user
    test_user_id = 1

    # Use products that exist in our database
    test_product_1 = 9
    test_product_2 = 18

    print()
    print("TEST 1: Clear existing cart")

    result = clear_cart(test_user_id)

    print(result["message"])

    print()
    print("TEST 2: Add Samsung Galaxy A 941")

    result = add_to_cart(
        test_user_id,
        test_product_1,
        2
    )

    print(result)

    print()
    print("TEST 3: Add OnePlus 640")

    result = add_to_cart(
        test_user_id,
        test_product_2,
        1
    )

    print(result)

    print()
    print("TEST 4: View cart")

    display_cart(test_user_id)

    print()
    print("TEST 5: Cart total")

    total = get_cart_total(test_user_id)

    print(f"Cart total: ₹{total:,.2f}")

    print()
    print("TEST 6: Remove OnePlus 640")

    result = remove_from_cart(
        test_user_id,
        test_product_2
    )

    print(result["message"])

    print()
    print("TEST 7: View cart after removal")

    display_cart(test_user_id)

    print()
    print("=" * 70)
    print("CART SERVICE TEST COMPLETED")
    print("=" * 70)