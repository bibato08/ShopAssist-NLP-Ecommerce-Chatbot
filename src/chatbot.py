
import os
import sys
import sqlite3
import joblib

# ============================================================
# SHOPASSIST CHATBOT
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DATABASE = os.path.join(
    BASE_DIR,
    "database",
    "shopassist.db"
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "models",
    "intent_model.pkl"
)

sys.path.insert(
    0,
    os.path.join(BASE_DIR, "src")
)

from entity_extractor import extract_entities

from product_service import (
    search_products,
    get_product_by_name
)

from cart_service import (
    add_to_cart,
    remove_from_cart,
    get_cart,
    get_cart_total
)

from order_service import (
    create_order,
    get_user_orders,
    get_order,
    cancel_order
)


# ============================================================
# DATABASE
# ============================================================

def get_connection():

    conn = sqlite3.connect(DATABASE)

    conn.row_factory = sqlite3.Row

    conn.execute(
        "PRAGMA foreign_keys = ON"
    )

    return conn


# ============================================================
# DEMO USER
# ============================================================

def get_demo_user():

    conn = get_connection()

    user = conn.execute(
        """
        SELECT user_id, name, email
        FROM users
        WHERE email = ?
        """,
        ("demo@shopassist.com",)
    ).fetchone()

    conn.close()

    return user


# ============================================================
# INTENT MODEL
# ============================================================

def load_intent_model():

    if not os.path.exists(MODEL_PATH):

        print("Intent model not found.")
        print(
            f"Expected location: {MODEL_PATH}"
        )

        sys.exit()

    return joblib.load(MODEL_PATH)


# ============================================================
# INTENT PREDICTION
# ============================================================

def predict_intent(model, text):

    intent = model.predict([text])[0]

    confidence = None

    if hasattr(model, "predict_proba"):

        probabilities = model.predict_proba([text])[0]

        confidence = max(probabilities)

    return intent, confidence


# ============================================================
# FORMAT CURRENCY
# ============================================================

def money(value):

    try:

        return f"₹{float(value):,.0f}"

    except Exception:

        return "₹0"


# ============================================================
# PRODUCT SEARCH
# ============================================================

def handle_product_search(entities):

    results = search_products(
        brand=entities.get("brand"),
        category=entities.get("category"),
        min_price=entities.get("min_price"),
        max_price=entities.get("max_price"),
        limit=10
    )

    if not results:

        return (
            "Sorry, I couldn't find any products matching "
            "your requirements."
        )

    response = (
        f"I found {len(results)} product(s):\n\n"
    )

    for product in results:

        response += (
            f"🛍️ {product['product_name']}\n"
            f"Brand: {product['brand']}\n"
            f"Category: {product['category']}\n"
            f"Price: {money(product['price'])}\n"
            f"Discount: {product['discount']}%\n"
            f"Rating: ⭐ {product['rating']}/5\n"
            f"Stock: {product['stock']}\n"
            f"--------------------\n"
        )

    return response


# ============================================================
# GET PRODUCT RESULTS FOR STREAMLIT
# ============================================================

def get_product_results(model, message):

    intent, confidence = predict_intent(
        model,
        message
    )

    product_intents = {
        "product_search",
        "product_filter",
        "brand_search",
        "category_search",
        "price_search",
        "best_product",
        "recommend_product"
    }

    if intent not in product_intents:

        return []

    entities = extract_entities(message)

    results = search_products(
        brand=entities.get("brand"),
        category=entities.get("category"),
        min_price=entities.get("min_price"),
        max_price=entities.get("max_price"),
        limit=10
    )

    return results


# ============================================================
# PRODUCT DETAILS
# ============================================================

def handle_product_details(entities):

    product_name = entities.get("product")

    if not product_name:

        return (
            "Please tell me the product name.\n"
            "Example: Tell me about Galaxy A 941."
        )

    product = get_product_by_name(
        product_name
    )

    if not product:

        return (
            f"Sorry, I couldn't find a product named "
            f"'{product_name}'."
        )

    response = (
        "📦 PRODUCT DETAILS\n\n"
        f"Product: {product['product_name']}\n"
        f"Brand: {product['brand']}\n"
        f"Category: {product['category']}\n"
        f"Price: {money(product['price'])}\n"
        f"Discount: {product['discount']}%\n"
        f"Rating: ⭐ {product['rating']}/5\n"
        f"Stock: {product['stock']}\n"
    )

    if product["description"]:

        response += (
            f"Description: "
            f"{product['description']}\n"
        )

    if product["ram"]:

        response += (
            f"RAM: {product['ram']}\n"
        )

    if product["storage"]:

        response += (
            f"Storage: {product['storage']}\n"
        )

    if product["color"]:

        response += (
            f"Color: {product['color']}\n"
        )

    return response


# ============================================================
# ADD TO CART
# ============================================================

def handle_add_to_cart(
    user_id,
    entities
):

    product_name = entities.get(
        "product"
    )

    quantity = entities.get(
        "quantity",
        1
    )

    if not product_name:

        return (
            "Please tell me which product "
            "you want to add.\n"
            "Example: Add Galaxy A 941 "
            "to my cart."
        )

    try:

        quantity = int(quantity)

        if quantity <= 0:

            quantity = 1

    except Exception:

        quantity = 1

    product = get_product_by_name(
        product_name
    )

    if not product:

        return (
            f"Sorry, I couldn't find "
            f"'{product_name}'."
        )

    if product["stock"] <= 0:

        return (
            f"Sorry, {product['product_name']} "
            f"is currently out of stock."
        )

    result = add_to_cart(
        user_id=user_id,
        product_id=product["product_id"],
        quantity=quantity
    )

    if isinstance(result, dict):

        if result.get("success"):

            actual_quantity = result.get(
                "quantity",
                quantity
            )

            return (
                f"🛒 {product['product_name']} × "
                f"{actual_quantity} has been added "
                f"to your cart."
            )

        return result.get(
            "message",
            "Unable to add the product "
            "to your cart."
        )

    return str(result)


# ============================================================
# REMOVE FROM CART
# ============================================================

def handle_remove_from_cart(
    user_id,
    entities
):

    product_name = entities.get(
        "product"
    )

    if not product_name:

        return (
            "Please tell me which product "
            "you want to remove from your cart."
        )

    product = get_product_by_name(
        product_name
    )

    if not product:

        return (
            f"I couldn't find the product "
            f"'{product_name}'."
        )

    result = remove_from_cart(
        user_id=user_id,
        product_id=product["product_id"]
    )

    if isinstance(result, dict):

        return result.get(
            "message",
            "Product removed from your cart."
        )

    return str(result)


# ============================================================
# VIEW CART
# ============================================================

def handle_view_cart(user_id):

    cart = get_cart(user_id)

    if not cart:

        return "🛒 Your cart is empty."

    response = (
        "🛒 YOUR CART\n\n"
    )

    total = 0

    for item in cart:

        subtotal = (
            float(item["price"])
            * int(item["quantity"])
        )

        total += subtotal

        response += (
            f"• {item['product_name']}\n"
            f"  Brand: {item['brand']}\n"
            f"  {money(item['price'])} × "
            f"{item['quantity']}\n"
            f"  Subtotal: {money(subtotal)}\n\n"
        )

    response += (
        f"💰 Total: {money(total)}"
    )

    return response


# ============================================================
# CART TOTAL
# ============================================================

def handle_cart_total(user_id):

    total = get_cart_total(
        user_id
    )

    return (
        f"💰 Your current cart total is "
        f"{money(total)}."
    )


# ============================================================
# PLACE ORDER
# ============================================================

def handle_place_order(user_id):

    try:

        result = create_order(
            user_id
        )

        if not isinstance(result, dict):

            return str(result)

        if result.get("success"):

            order_id = result.get(
                "order_id"
            )

            total = result.get(
                "total_amount"
            )

            status = result.get(
                "status"
            )

            delivery = result.get(
                "expected_delivery"
            )

            response = (
                "✅ ORDER PLACED SUCCESSFULLY!\n\n"
                f"Order ID: #{order_id}\n"
                f"Total: {money(total)}\n"
                f"Status: {status}\n"
            )

            if delivery:

                response += (
                    f"Expected Delivery: "
                    f"{delivery}\n"
                )

            return response

        return result.get(
            "message",
            "Unable to place the order."
        )

    except Exception as e:

        return (
            "Sorry, I couldn't place "
            "your order.\n"
            f"Reason: {str(e)}"
        )


# ============================================================
# ORDER STATUS
# ============================================================

def handle_order_status(
    user_id,
    entities
):

    try:

        order_id = entities.get(
            "order_id"
        )

        # ----------------------------------------------------
        # SPECIFIC ORDER
        # ----------------------------------------------------

        if order_id:

            order = get_order(
                user_id=user_id,
                order_id=order_id
            )

            if not order:

                return (
                    f"I couldn't find order "
                    f"#{order_id}."
                )

            response = (
                f"📦 ORDER #{order['order_id']}\n\n"
                f"Status: {order['status']}\n"
                f"Total: "
                f"{money(order['total_amount'])}\n"
            )

            if order["expected_delivery"]:

                response += (
                    f"Expected Delivery: "
                    f"{order['expected_delivery']}\n"
                )

            return response

        # ----------------------------------------------------
        # ALL ORDERS
        # ----------------------------------------------------

        orders = get_user_orders(
            user_id
        )

        if not orders:

            return (
                "You don't have any orders yet."
            )

        response = (
            "📦 YOUR ORDERS\n\n"
        )

        for order in orders:

            response += (
                f"Order #{order['order_id']}\n"
                f"Status: {order['status']}\n"
                f"Total: "
                f"{money(order['total_amount'])}\n"
            )

            if order["expected_delivery"]:

                response += (
                    f"Expected Delivery: "
                    f"{order['expected_delivery']}\n"
                )

            response += "\n"

        return response

    except Exception as e:

        return (
            "Sorry, I couldn't check "
            "your order.\n"
            f"Reason: {str(e)}"
        )


# ============================================================
# CANCEL ORDER
# ============================================================

def handle_cancel_order(
    user_id,
    entities
):

    try:

        order_id = entities.get(
            "order_id"
        )

        if not order_id:

            return (
                "Please provide your order ID.\n"
                "Example: Cancel order 1."
            )

        result = cancel_order(
            user_id=user_id,
            order_id=order_id
        )

        if isinstance(result, dict):

            return result.get(
                "message",
                "Order cancellation completed."
            )

        return str(result)

    except Exception as e:

        return (
            "Sorry, I couldn't cancel "
            "your order.\n"
            f"Reason: {str(e)}"
        )


# ============================================================
# RECOMMEND PRODUCT
# ============================================================

def handle_recommendation(entities):

    results = search_products(
        brand=entities.get("brand"),
        category=entities.get("category"),
        min_price=entities.get("min_price"),
        max_price=entities.get("max_price"),
        limit=10
    )

    if not results:

        return (
            "I couldn't find products matching "
            "your requirements."
        )

    results = sorted(
        results,
        key=lambda x: (
            float(x["rating"]),
            -float(x["price"])
        ),
        reverse=True
    )

    results = results[:5]

    response = (
        "⭐ HERE ARE SOME HIGHLY-RATED "
        "OPTIONS:\n\n"
    )

    for product in results:

        response += (
            f"🛍️ {product['product_name']}\n"
            f"Brand: {product['brand']}\n"
            f"Price: {money(product['price'])}\n"
            f"Rating: ⭐ {product['rating']}/5\n"
            f"--------------------\n"
        )

    return response


# ============================================================
# BEST PRODUCT
# ============================================================

def handle_best_product(entities):

    results = search_products(
        brand=entities.get("brand"),
        category=entities.get("category"),
        min_price=entities.get("min_price"),
        max_price=entities.get("max_price"),
        limit=10
    )

    if not results:

        return (
            "I couldn't find products matching "
            "your requirements."
        )

    results = sorted(
        results,
        key=lambda x: float(
            x["rating"]
        ),
        reverse=True
    )

    best = results[0]

    return (
        "🏆 HIGHEST-RATED PRODUCT\n\n"
        f"🛍️ {best['product_name']}\n"
        f"Brand: {best['brand']}\n"
        f"Category: {best['category']}\n"
        f"Price: {money(best['price'])}\n"
        f"Rating: ⭐ {best['rating']}/5\n"
        f"Stock: {best['stock']}"
    )


# ============================================================
# PRICE SEARCH
# ============================================================

def handle_price_search(entities):

    product_name = entities.get(
        "product"
    )

    if product_name:

        product = get_product_by_name(
            product_name
        )

        if product:

            return (
                f"💰 {product['product_name']} costs "
                f"{money(product['price'])}.\n"
                f"Discount: {product['discount']}%"
            )

    results = search_products(
        brand=entities.get("brand"),
        category=entities.get("category"),
        min_price=entities.get("min_price"),
        max_price=entities.get("max_price"),
        limit=10
    )

    if not results:

        return (
            "Sorry, I couldn't find any "
            "matching products."
        )

    response = (
        "💰 PRODUCT PRICES\n\n"
    )

    for product in results[:5]:

        response += (
            f"🛍️ {product['product_name']}\n"
            f"Price: {money(product['price'])}\n"
            f"--------------------\n"
        )

    return response


# ============================================================
# COMPARE PRODUCTS
# ============================================================

def handle_compare_products(entities):

    product_name = entities.get(
        "product"
    )

    if not product_name:

        return (
            "Please tell me the products "
            "you want to compare."
        )

    results = search_products(
        brand=entities.get("brand"),
        category=entities.get("category"),
        min_price=entities.get("min_price"),
        max_price=entities.get("max_price"),
        limit=10
    )

    if len(results) < 2:

        return (
            "Please provide two products "
            "to compare."
        )

    first = results[0]
    second = results[1]

    return (
        "⚖️ PRODUCT COMPARISON\n\n"

        f"1. {first['product_name']}\n"
        f"Brand: {first['brand']}\n"
        f"Price: {money(first['price'])}\n"
        f"Rating: ⭐ {first['rating']}/5\n\n"

        f"2. {second['product_name']}\n"
        f"Brand: {second['brand']}\n"
        f"Price: {money(second['price'])}\n"
        f"Rating: ⭐ {second['rating']}/5"
    )


# ============================================================
# MAIN INTENT HANDLER
# ============================================================

def process_message(
    model,
    user_id,
    message
):

    intent, confidence = predict_intent(
        model,
        message
    )

    entities = extract_entities(
        message
    )

    # ========================================================
    # GREETING
    # ========================================================

    if intent == "greeting":

        return (
            "Hello! 👋 Welcome to ShopAssist.\n"
            "What are you looking for today?"
        )

    # ========================================================
    # GOODBYE
    # ========================================================

    if intent == "goodbye":

        return (
            "Goodbye! 👋 Thanks for shopping "
            "with ShopAssist."
        )

    # ========================================================
    # HELP
    # ========================================================

    if intent == "help":

        return (
            "🤖 I can help you with:\n\n"
            "• Find products\n"
            "• Search by brand\n"
            "• Search by category\n"
            "• Filter by price\n"
            "• Recommend products\n"
            "• Compare products\n"
            "• View product details\n"
            "• Add products to cart\n"
            "• Remove products from cart\n"
            "• View your cart\n"
            "• Check cart total\n"
            "• Place orders\n"
            "• Check order status\n"
            "• Cancel orders"
        )

    # ========================================================
    # PRODUCT SEARCH
    # ========================================================

    if intent in (
        "product_search",
        "product_filter",
        "brand_search",
        "category_search"
    ):

        return handle_product_search(
            entities
        )

    # ========================================================
    # PRODUCT DETAILS
    # ========================================================

    if intent == "product_details":

        return handle_product_details(
            entities
        )

    # ========================================================
    # PRICE SEARCH
    # ========================================================

    if intent == "price_search":

        return handle_price_search(
            entities
        )

    # ========================================================
    # BEST PRODUCT
    # ========================================================

    if intent == "best_product":

        return handle_best_product(
            entities
        )

    # ========================================================
    # RECOMMENDATION
    # ========================================================

    if intent == "recommend_product":

        return handle_recommendation(
            entities
        )

    # ========================================================
    # COMPARE
    # ========================================================

    if intent == "compare_products":

        return handle_compare_products(
            entities
        )

    # ========================================================
    # ADD TO CART
    # ========================================================

    if intent == "add_to_cart":

        return handle_add_to_cart(
            user_id,
            entities
        )

    # ========================================================
    # REMOVE FROM CART
    # ========================================================

    if intent == "remove_from_cart":

        return handle_remove_from_cart(
            user_id,
            entities
        )

    # ========================================================
    # VIEW CART
    # ========================================================

    if intent == "view_cart":

        return handle_view_cart(
            user_id
        )

    # ========================================================
    # CART TOTAL
    # ========================================================

    if intent == "cart_total":

        return handle_cart_total(
            user_id
        )

    # ========================================================
    # PLACE ORDER
    # ========================================================

    if intent == "place_order":

        return handle_place_order(
            user_id
        )

    # ========================================================
    # ORDER STATUS
    # ========================================================

    if intent == "order_status":

        return handle_order_status(
            user_id,
            entities
        )

    # ========================================================
    # CANCEL ORDER
    # ========================================================

    if intent == "cancel_order":

        return handle_cancel_order(
            user_id,
            entities
        )

    # ========================================================
    # FALLBACK
    # ========================================================

    return (
        "I'm not completely sure what you're looking for. "
        "Could you please rephrase your request?"
    )


# ============================================================
# MAIN CHAT LOOP
# ============================================================

def main():

    print("=" * 60)
    print("SHOPASSIST CHATBOT")
    print("=" * 60)
    print()

    # --------------------------------------------------------
    # CHECK DATABASE
    # --------------------------------------------------------

    if not os.path.exists(DATABASE):

        print("Database not found.")

        print(
            f"Expected: {DATABASE}"
        )

        return

    # --------------------------------------------------------
    # LOAD DEMO USER
    # --------------------------------------------------------

    user = get_demo_user()

    if not user:

        print(
            "Demo user not found."
        )

        print(
            "Run this command first:"
        )

        print(
            "python data/create_demo_user.py"
        )

        return

    user_id = user["user_id"]

    print(
        f"Logged in as: {user['name']}"
    )

    print(
        f"User ID: {user_id}"
    )

    print()

    print(
        "Type 'exit', 'quit', or 'q' "
        "to stop the chatbot."
    )

    print()

    # --------------------------------------------------------
    # LOAD MODEL
    # --------------------------------------------------------

    model = load_intent_model()

    # --------------------------------------------------------
    # CHAT LOOP
    # --------------------------------------------------------

    while True:

        try:

            user_input = input(
                "You: "
            ).strip()

        except (
            KeyboardInterrupt,
            EOFError
        ):

            print()

            print(
                "ShopAssist: Goodbye! 👋 "
                "Thanks for shopping with ShopAssist."
            )

            break

        if not user_input:

            continue

        # ----------------------------------------------------
        # EXIT
        # ----------------------------------------------------

        if user_input.lower() in (
            "exit",
            "quit",
            "q"
        ):

            print()

            print(
                "ShopAssist: Goodbye! 👋 "
                "Thanks for shopping with ShopAssist."
            )

            break

        # ----------------------------------------------------
        # PROCESS MESSAGE
        # ----------------------------------------------------

        try:

            response = process_message(
                model,
                user_id,
                user_input
            )

            print()

            print(
                "ShopAssist:",
                response
            )

            print()

        except Exception as e:

            print()

            print(
                "ShopAssist: Sorry, "
                "something went wrong."
            )

            print(
                f"Error: {e}"
            )

            print()


# ============================================================
# RUN CHATBOT
# ============================================================

if __name__ == "__main__":

    main()

