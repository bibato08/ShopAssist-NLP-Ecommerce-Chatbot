import re
import sqlite3


DATABASE = "database/shopassist.db"


# ==========================================
# GET VALUES FROM DATABASE
# ==========================================

def get_database_values():

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    # --------------------------------------
    # Get brands
    # --------------------------------------

    cursor.execute("""
        SELECT DISTINCT brand
        FROM products
        WHERE brand IS NOT NULL
    """)

    brands = [
        row[0]
        for row in cursor.fetchall()
    ]

    # --------------------------------------
    # Get categories
    # --------------------------------------

    cursor.execute("""
        SELECT DISTINCT category
        FROM products
        WHERE category IS NOT NULL
    """)

    categories = [
        row[0]
        for row in cursor.fetchall()
    ]

    # --------------------------------------
    # Get product names
    # --------------------------------------

    cursor.execute("""
        SELECT DISTINCT product_name
        FROM products
        WHERE product_name IS NOT NULL
    """)

    products = [
        row[0]
        for row in cursor.fetchall()
    ]

    conn.close()

    return brands, categories, products


# ==========================================
# EXTRACT BRAND
# ==========================================

def extract_brand(text, brands):

    text_lower = text.lower()

    # Check longest brand names first
    sorted_brands = sorted(
        brands,
        key=len,
        reverse=True
    )

    for brand in sorted_brands:

        pattern = r"\b" + re.escape(
            brand.lower()
        ) + r"\b"

        if re.search(pattern, text_lower):

            return brand

    return None


# ==========================================
# EXTRACT CATEGORY
# ==========================================

def extract_category(text, categories):

    text_lower = text.lower()

    # --------------------------------------
    # Headphones
    # Check BEFORE phone
    # because "headphones" contains "phone"
    # --------------------------------------

    if re.search(r"\bheadphones?\b", text_lower):

        for category in categories:

            if category.lower() == "headphones":

                return category

    # --------------------------------------
    # Smartphone
    # --------------------------------------

    if (
        re.search(r"\bsmartphones?\b", text_lower)
        or re.search(r"\bphones?\b", text_lower)
        or re.search(r"\bmobile\b", text_lower)
        or re.search(r"\bmobile\s+phones?\b", text_lower)
    ):

        for category in categories:

            if category.lower() == "smartphone":

                return category

    # --------------------------------------
    # Laptop
    # --------------------------------------

    if re.search(r"\blaptops?\b", text_lower):

        for category in categories:

            if category.lower() == "laptop":

                return category

    # --------------------------------------
    # Smartwatch
    # --------------------------------------

    if (
        re.search(r"\bsmartwatches?\b", text_lower)
        or re.search(r"\bsmart\s+watches?\b", text_lower)
        or re.search(r"\bwatches?\b", text_lower)
    ):

        for category in categories:

            if category.lower() == "smartwatch":

                return category

    # --------------------------------------
    # Tablet
    # --------------------------------------

    if re.search(r"\btablets?\b", text_lower):

        for category in categories:

            if category.lower() == "tablet":

                return category

    # --------------------------------------
    # Television / TV
    # --------------------------------------

    if (
        re.search(r"\btelevisions?\b", text_lower)
        or re.search(r"\btvs?\b", text_lower)
    ):

        for category in categories:

            if category.lower() == "television":

                return category

    # --------------------------------------
    # Camera
    # --------------------------------------

    if re.search(r"\bcameras?\b", text_lower):

        for category in categories:

            if category.lower() == "camera":

                return category

    # --------------------------------------
    # Gaming
    # --------------------------------------

    if (
        re.search(r"\bgaming\b", text_lower)
        or re.search(r"\bgames?\b", text_lower)
    ):

        for category in categories:

            if category.lower() == "gaming":

                return category

    # --------------------------------------
    # Monitor
    # --------------------------------------

    if re.search(r"\bmonitors?\b", text_lower):

        for category in categories:

            if category.lower() == "monitor":

                return category

    # --------------------------------------
    # Accessories
    # --------------------------------------

    if re.search(r"\baccessor(?:y|ies)\b", text_lower):

        for category in categories:

            if category.lower() == "accessories":

                return category

    # --------------------------------------
    # General database category matching
    # --------------------------------------

    sorted_categories = sorted(
        categories,
        key=len,
        reverse=True
    )

    for category in sorted_categories:

        if category.lower() in text_lower:

            return category

    return None


# ==========================================
# EXTRACT MAXIMUM PRICE
# ==========================================

def extract_max_price(text):

    text_lower = text.lower()

    patterns = [

        r"under\s*[₹rs.]?\s*([\d,]+)",

        r"below\s*[₹rs.]?\s*([\d,]+)",

        r"less\s+than\s*[₹rs.]?\s*([\d,]+)",

        r"cheaper\s+than\s*[₹rs.]?\s*([\d,]+)",

        r"upto\s*[₹rs.]?\s*([\d,]+)",

        r"up\s+to\s*[₹rs.]?\s*([\d,]+)",

        r"within\s*[₹rs.]?\s*([\d,]+)",

        r"maximum\s*[₹rs.]?\s*([\d,]+)",

        r"max\s*[₹rs.]?\s*([\d,]+)",

        r"budget\s*(?:of|is)?\s*[₹rs.]?\s*([\d,]+)",

        r"price\s*(?:under|below)\s*[₹rs.]?\s*([\d,]+)"

    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text_lower
        )

        if match:

            price = match.group(1)

            price = price.replace(",", "")

            return float(price)

    return None


# ==========================================
# EXTRACT MINIMUM PRICE
# ==========================================

def extract_min_price(text):

    text_lower = text.lower()

    patterns = [

        r"above\s*[₹rs.]?\s*([\d,]+)",

        r"over\s*[₹rs.]?\s*([\d,]+)",

        r"more\s+than\s*[₹rs.]?\s*([\d,]+)",

        r"minimum\s*[₹rs.]?\s*([\d,]+)",

        r"at\s+least\s*[₹rs.]?\s*([\d,]+)",

        r"starting\s+from\s*[₹rs.]?\s*([\d,]+)",

        r"from\s*[₹rs.]?\s*([\d,]+)"

    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text_lower
        )

        if match:

            price = match.group(1)

            price = price.replace(",", "")

            return float(price)

    return None


# ==========================================
# EXTRACT QUANTITY
# ==========================================

def extract_quantity(text):

    text_lower = text.lower()

    patterns = [

        # Example:
        # add 2 items
        # buy 3 phones
        r"\b(\d+)\s*(?:items?|pieces?|units?)\b",

        # Example:
        # quantity 3
        # quantity is 3
        # quantity of 3
        r"\bquantity\s*(?:is|of)?\s*(\d+)\b",

        # Example:
        # add 2
        # add 3 phones
        r"\badd\s+(\d+)\b",

        # Example:
        # buy 3
        # buy 3 phones
        r"\bbuy\s+(\d+)\b",

        # Example:
        # 2 x phone
        r"\b(\d+)\s*x\b"

    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text_lower
        )

        if match:

            quantity = int(
                match.group(1)
            )

            if quantity > 0:

                return quantity

    # Default quantity
    return 1


# ==========================================
# EXTRACT ORDER ID
# ==========================================

def extract_order_id(text):

    text_lower = text.lower()

    patterns = [

        # Cancel order 1
        r"\border\s+(\d+)\b",

        # Cancel order #1
        r"\border\s*#\s*(\d+)\b",

        # Order ID 1
        r"\border\s+id\s*[:#-]?\s*(\d+)\b",

        # Order number 1
        r"\border\s+number\s*[:#-]?\s*(\d+)\b",

        # Order no 1
        r"\border\s+no\.?\s*[:#-]?\s*(\d+)\b",

        # #1
        r"\#\s*(\d+)\b"

    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text_lower
        )

        if match:

            return int(
                match.group(1)
            )

    return None


# ==========================================
# EXTRACT PRODUCT NAME
# ==========================================

def extract_product(text, products):

    text_lower = text.lower()

    # Check longest product names first
    sorted_products = sorted(
        products,
        key=len,
        reverse=True
    )

    for product in sorted_products:

        product_lower = product.lower()

        if product_lower in text_lower:

            return product

    return None


# ==========================================
# MAIN ENTITY EXTRACTION
# ==========================================

def extract_entities(text):

    brands, categories, products = get_database_values()

    # --------------------------------------
    # Extract order ID
    # --------------------------------------

    order_id = extract_order_id(text)

    # --------------------------------------
    # Extract quantity
    # --------------------------------------

    quantity = extract_quantity(text)

    # --------------------------------------
    # IMPORTANT:
    # "order 1" is an order ID, not quantity
    # --------------------------------------

    if order_id is not None:

        quantity = 1

    entities = {

        "brand": extract_brand(
            text,
            brands
        ),

        "category": extract_category(
            text,
            categories
        ),

        "product": extract_product(
            text,
            products
        ),

        "max_price": extract_max_price(
            text
        ),

        "min_price": extract_min_price(
            text
        ),

        "quantity": quantity,

        "order_id": order_id

    }

    return entities


# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    test_sentences = [

        "I need a Samsung phone under 20000",

        "show me OnePlus phones",

        "find laptops below 60000",

        "I want headphones under 5000",

        "add 2 Galaxy 769 to my cart",

        "show me Apple products",

        "find products above 30000",

        "I want a smartwatch",

        "buy 3 items",

        "show me tablets under 30000",

        "I need a TV below 50000",

        "find cameras above 20000",

        "add 2 phones to my cart",

        "buy 3 headphones",

        "show products from 10000 to 50000",

        # Order tests
        "Cancel order 1",

        "cancel order #1",

        "I want to cancel order number 1",

        "cancel order id 1",

        "where is order 1",

        "show me order 1",

        "check order no 1"

    ]

    print("=" * 60)

    print("SHOPASSIST ENTITY EXTRACTION TEST")

    print("=" * 60)

    for sentence in test_sentences:

        print("\nUser:", sentence)

        entities = extract_entities(sentence)

        print("Entities:")

        for key, value in entities.items():

            print(
                f"  {key}: {value}"
            )