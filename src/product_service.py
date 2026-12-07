import sqlite3


DATABASE = "database/shopassist.db"


# ==========================================
# SEARCH PRODUCTS
# ==========================================

def search_products(
    brand=None,
    category=None,
    min_price=None,
    max_price=None,
    min_rating=None,
    sort_by=None,
    limit=10
):

    conn = sqlite3.connect(DATABASE)

    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    # --------------------------------------
    # Base query
    # --------------------------------------

    query = """
        SELECT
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
        FROM products
        WHERE 1 = 1
    """

    parameters = []

    # --------------------------------------
    # Brand filter
    # --------------------------------------

    if brand:

        query += """
            AND LOWER(brand) = LOWER(?)
        """

        parameters.append(brand)

    # --------------------------------------
    # Category filter
    # --------------------------------------

    if category:

        query += """
            AND LOWER(category) = LOWER(?)
        """

        parameters.append(category)

    # --------------------------------------
    # Minimum price
    # --------------------------------------

    if min_price is not None:

        query += """
            AND price >= ?
        """

        parameters.append(min_price)

    # --------------------------------------
    # Maximum price
    # --------------------------------------

    if max_price is not None:

        query += """
            AND price <= ?
        """

        parameters.append(max_price)

    # --------------------------------------
    # Minimum rating
    # --------------------------------------

    if min_rating is not None:

        query += """
            AND rating >= ?
        """

        parameters.append(min_rating)

    # --------------------------------------
    # Sorting
    # --------------------------------------

    if sort_by == "price_low":

        query += """
            ORDER BY price ASC
        """

    elif sort_by == "price_high":

        query += """
            ORDER BY price DESC
        """

    elif sort_by == "rating":

        query += """
            ORDER BY rating DESC, price ASC
        """

    elif sort_by == "discount":

        query += """
            ORDER BY discount DESC
        """

    else:

        query += """
            ORDER BY rating DESC
        """

    # --------------------------------------
    # Limit
    # --------------------------------------

    query += """
        LIMIT ?
    """

    parameters.append(limit)

    # --------------------------------------
    # Execute query
    # --------------------------------------

    cursor.execute(
        query,
        parameters
    )

    products = cursor.fetchall()

    conn.close()

    return products


# ==========================================
# SEARCH PRODUCT BY NAME
# ==========================================

def get_product_by_name(product_name):

    conn = sqlite3.connect(DATABASE)

    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    query = """
        SELECT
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
        FROM products
        WHERE LOWER(product_name) = LOWER(?)
        LIMIT 1
    """

    cursor.execute(
        query,
        (product_name,)
    )

    product = cursor.fetchone()

    conn.close()

    return product


# ==========================================
# GET BEST PRODUCT
# ==========================================

def get_best_product(
    brand=None,
    category=None,
    max_price=None,
    min_price=None
):

    products = search_products(
        brand=brand,
        category=category,
        min_price=min_price,
        max_price=max_price,
        sort_by="rating",
        limit=1
    )

    if products:

        return products[0]

    return None


# ==========================================
# GET PRODUCT COUNT
# ==========================================

def get_product_count(
    brand=None,
    category=None,
    min_price=None,
    max_price=None
):

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    query = """
        SELECT COUNT(*)
        FROM products
        WHERE 1 = 1
    """

    parameters = []

    if brand:

        query += """
            AND LOWER(brand) = LOWER(?)
        """

        parameters.append(brand)

    if category:

        query += """
            AND LOWER(category) = LOWER(?)
        """

        parameters.append(category)

    if min_price is not None:

        query += """
            AND price >= ?
        """

        parameters.append(min_price)

    if max_price is not None:

        query += """
            AND price <= ?
        """

        parameters.append(max_price)

    cursor.execute(
        query,
        parameters
    )

    count = cursor.fetchone()[0]

    conn.close()

    return count


# ==========================================
# DISPLAY PRODUCTS
# ==========================================

def display_products(products):

    print("\n" + "=" * 70)

    print("PRODUCT SEARCH RESULTS")

    print("=" * 70)

    if not products:

        print("No products found.")

        return

    for product in products:

        print(
            f"\nID       : {product['product_id']}"
        )

        print(
            f"Product  : {product['product_name']}"
        )

        print(
            f"Brand    : {product['brand']}"
        )

        print(
            f"Category : {product['category']}"
        )

        print(
            f"Price    : ₹{product['price']:,.2f}"
        )

        print(
            f"Discount : {product['discount']}%"
        )

        print(
            f"Rating   : {product['rating']}/5"
        )

        print(
            f"Stock    : {product['stock']}"
        )

        print("-" * 70)


# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    print("=" * 70)

    print("SHOPASSIST PRODUCT SEARCH SERVICE TEST")

    print("=" * 70)


    # --------------------------------------
    # TEST 1
    # Samsung smartphones under ₹20,000
    # --------------------------------------

    print(
        "\nTEST 1: Samsung smartphones under ₹20,000"
    )

    products = search_products(
        brand="Samsung",
        category="Smartphone",
        max_price=20000,
        limit=5
    )

    display_products(products)


    # --------------------------------------
    # TEST 2
    # Laptops below ₹60,000
    # --------------------------------------

    print(
        "\nTEST 2: Laptops below ₹60,000"
    )

    products = search_products(
        category="Laptop",
        max_price=60000,
        limit=5
    )

    display_products(products)


    # --------------------------------------
    # TEST 3
    # OnePlus phones
    # --------------------------------------

    print(
        "\nTEST 3: OnePlus smartphones"
    )

    products = search_products(
        brand="OnePlus",
        category="Smartphone",
        limit=5
    )

    display_products(products)


    # --------------------------------------
    # TEST 4
    # Headphones below ₹5,000
    # --------------------------------------

    print(
        "\nTEST 4: Headphones below ₹5,000"
    )

    products = search_products(
        category="Headphones",
        max_price=5000,
        limit=5
    )

    display_products(products)


    # --------------------------------------
    # TEST 5
    # Highest-rated smartphones
    # --------------------------------------

    print(
        "\nTEST 5: Highest-rated smartphones"
    )

    products = search_products(
        category="Smartphone",
        sort_by="rating",
        limit=5
    )

    display_products(products)


    # --------------------------------------
    # TEST 6
    # Products between ₹10,000 and ₹50,000
    # --------------------------------------

    print(
        "\nTEST 6: Products between ₹10,000 and ₹50,000"
    )

    products = search_products(
        min_price=10000,
        max_price=50000,
        limit=5
    )

    display_products(products)


    # --------------------------------------
    # TEST 7
    # Product count
    # --------------------------------------

    print(
        "\nTEST 7: Samsung smartphone count"
    )

    count = get_product_count(
        brand="Samsung",
        category="Smartphone"
    )

    print(
        f"Samsung smartphones available: {count}"
    )


    # --------------------------------------
    # TEST 8
    # Best product
    # --------------------------------------

    print(
        "\nTEST 8: Best smartphone under ₹30,000"
    )

    product = get_best_product(
        category="Smartphone",
        max_price=30000
    )

    if product:

        display_products([product])

    else:

        print("No product found.")