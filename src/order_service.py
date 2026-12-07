import sqlite3
from datetime import datetime, timedelta


# ============================================================
# CONFIGURATION
# ============================================================

DATABASE = "database/shopassist.db"


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():

    conn = sqlite3.connect(DATABASE)

    conn.row_factory = sqlite3.Row

    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# ============================================================
# CHECKOUT / CREATE ORDER
# ============================================================

def create_order(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    try:

        # ----------------------------------------------------
        # Get cart items
        # ----------------------------------------------------

        cursor.execute("""
            SELECT
                c.product_id,
                c.quantity,
                p.product_name,
                p.price,
                p.stock
            FROM cart c
            JOIN products p
                ON c.product_id = p.product_id
            WHERE c.user_id = ?
        """, (user_id,))

        cart_items = cursor.fetchall()

        # ----------------------------------------------------
        # Check empty cart
        # ----------------------------------------------------

        if not cart_items:

            return {
                "success": False,
                "message": "Your cart is empty."
            }

        # ----------------------------------------------------
        # Check stock
        # ----------------------------------------------------

        for item in cart_items:

            if item["quantity"] > item["stock"]:

                return {
                    "success": False,
                    "message": (
                        f"Not enough stock for "
                        f"{item['product_name']}. "
                        f"Available stock: {item['stock']}."
                    )
                }

        # ----------------------------------------------------
        # Calculate total
        # ----------------------------------------------------

        total_amount = 0

        for item in cart_items:

            total_amount += (
                item["price"] * item["quantity"]
            )

        # ----------------------------------------------------
        # Expected delivery
        # ----------------------------------------------------

        expected_delivery = (
            datetime.now() + timedelta(days=5)
        ).strftime("%Y-%m-%d")

        # ----------------------------------------------------
        # Create order
        # ----------------------------------------------------

        cursor.execute("""
            INSERT INTO orders (
                user_id,
                total_amount,
                status,
                expected_delivery
            )
            VALUES (?, ?, ?, ?)
        """, (
            user_id,
            total_amount,
            "Placed",
            expected_delivery
        ))

        order_id = cursor.lastrowid

        # ----------------------------------------------------
        # Create order items
        # ----------------------------------------------------

        for item in cart_items:

            cursor.execute("""
                INSERT INTO order_items (
                    order_id,
                    product_id,
                    quantity,
                    price
                )
                VALUES (?, ?, ?, ?)
            """, (
                order_id,
                item["product_id"],
                item["quantity"],
                item["price"]
            ))

            # Reduce product stock

            cursor.execute("""
                UPDATE products
                SET stock = stock - ?
                WHERE product_id = ?
            """, (
                item["quantity"],
                item["product_id"]
            ))

        # ----------------------------------------------------
        # Clear cart
        # ----------------------------------------------------

        cursor.execute("""
            DELETE FROM cart
            WHERE user_id = ?
        """, (user_id,))

        conn.commit()

        return {
            "success": True,
            "order_id": order_id,
            "total_amount": total_amount,
            "status": "Placed",
            "expected_delivery": expected_delivery,
            "message": (
                "Your order has been placed successfully."
            )
        }

    except Exception as e:

        conn.rollback()

        return {
            "success": False,
            "message": f"Order failed: {e}"
        }

    finally:

        conn.close()


# ============================================================
# GET ORDER BY ID
# ============================================================

def get_order(user_id, order_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            order_id,
            user_id,
            order_date,
            total_amount,
            status,
            expected_delivery
        FROM orders
        WHERE order_id = ?
        AND user_id = ?
    """, (
        order_id,
        user_id
    ))

    order = cursor.fetchone()

    conn.close()

    if not order:

        return None

    return dict(order)


# ============================================================
# GET ORDER ITEMS
# ============================================================

def get_order_items(order_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            oi.order_item_id,
            oi.order_id,
            oi.product_id,
            oi.quantity,
            oi.price,
            p.product_name,
            p.brand
        FROM order_items oi
        JOIN products p
            ON oi.product_id = p.product_id
        WHERE oi.order_id = ?
    """, (order_id,))

    items = cursor.fetchall()

    conn.close()

    return [dict(item) for item in items]


# ============================================================
# GET USER ORDERS
# ============================================================

def get_user_orders(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            order_id,
            order_date,
            total_amount,
            status,
            expected_delivery
        FROM orders
        WHERE user_id = ?
        ORDER BY order_id DESC
    """, (user_id,))

    orders = cursor.fetchall()

    conn.close()

    return [dict(order) for order in orders]


# ============================================================
# CANCEL ORDER
# ============================================================

def cancel_order(user_id, order_id):

    conn = get_connection()

    cursor = conn.cursor()

    try:

        # ----------------------------------------------------
        # Find order
        # ----------------------------------------------------

        cursor.execute("""
            SELECT
                order_id,
                status
            FROM orders
            WHERE order_id = ?
            AND user_id = ?
        """, (
            order_id,
            user_id
        ))

        order = cursor.fetchone()

        if not order:

            return {
                "success": False,
                "message": "Order not found."
            }

        # ----------------------------------------------------
        # Check status
        # ----------------------------------------------------

        if order["status"] == "Cancelled":

            return {
                "success": False,
                "message": "This order is already cancelled."
            }

        # ----------------------------------------------------
        # Get order items
        # ----------------------------------------------------

        cursor.execute("""
            SELECT
                product_id,
                quantity
            FROM order_items
            WHERE order_id = ?
        """, (order_id,))

        items = cursor.fetchall()

        # ----------------------------------------------------
        # Restore stock
        # ----------------------------------------------------

        for item in items:

            cursor.execute("""
                UPDATE products
                SET stock = stock + ?
                WHERE product_id = ?
            """, (
                item["quantity"],
                item["product_id"]
            ))

        # ----------------------------------------------------
        # Update order status
        # ----------------------------------------------------

        cursor.execute("""
            UPDATE orders
            SET status = ?
            WHERE order_id = ?
            AND user_id = ?
        """, (
            "Cancelled",
            order_id,
            user_id
        ))

        conn.commit()

        return {
            "success": True,
            "message": (
                f"Order #{order_id} "
                "has been cancelled successfully."
            )
        }

    except Exception as e:

        conn.rollback()

        return {
            "success": False,
            "message": f"Cancellation failed: {e}"
        }

    finally:

        conn.close()


# ============================================================
# TEST ORDER SERVICE
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("ORDER SERVICE TEST")
    print("=" * 60)

    USER_ID = 1

    print()
    print("Checking current orders...")

    orders = get_user_orders(USER_ID)

    if not orders:

        print("No orders found.")

    else:

        for order in orders:

            print(
                f"Order #{order['order_id']} | "
                f"₹{order['total_amount']:,.0f} | "
                f"{order['status']} | "
                f"Delivery: "
                f"{order['expected_delivery']}"
            )

    print()
    print("ORDER SERVICE READY")