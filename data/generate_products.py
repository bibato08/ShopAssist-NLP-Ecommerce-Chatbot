import pandas as pd
import random
import sqlite3
import os

random.seed(42)

# ==========================================
# CONFIGURATION
# ==========================================

TOTAL_PER_CATEGORY = 80

OUTPUT_CSV = "data/products.csv"
DATABASE = "database/shopassist.db"


# ==========================================
# REALISTIC PRODUCT CATALOG
# ==========================================

catalog = {

    "Smartphone": {
        "Samsung": [
            "Galaxy S",
            "Galaxy A",
            "Galaxy M",
            "Galaxy F"
        ],
        "Apple": [
            "iPhone"
        ],
        "OnePlus": [
            "OnePlus Nord",
            "OnePlus"
        ],
        "Xiaomi": [
            "Redmi Note",
            "Redmi",
            "Xiaomi"
        ],
        "Realme": [
            "Realme",
            "Realme Narzo"
        ],
        "Vivo": [
            "Vivo V",
            "Vivo Y"
        ],
        "Oppo": [
            "Oppo Reno",
            "Oppo A"
        ],
        "Motorola": [
            "Moto G",
            "Moto Edge"
        ]
    },

    "Laptop": {
        "Apple": [
            "MacBook Air",
            "MacBook Pro"
        ],
        "Dell": [
            "Inspiron",
            "Vostro",
            "XPS"
        ],
        "HP": [
            "Pavilion",
            "Victus",
            "Envy"
        ],
        "Lenovo": [
            "IdeaPad",
            "ThinkPad",
            "Legion"
        ],
        "Asus": [
            "VivoBook",
            "ROG",
            "TUF Gaming"
        ],
        "Acer": [
            "Aspire",
            "Swift",
            "Nitro"
        ],
        "MSI": [
            "Modern",
            "Katana",
            "Prestige"
        ]
    },

    "Headphones": {
        "JBL": [
            "Tune",
            "Live",
            "Quantum"
        ],
        "Sony": [
            "WH",
            "WF",
            "XB"
        ],
        "Bose": [
            "QuietComfort",
            "SoundLink"
        ],
        "Sennheiser": [
            "Momentum",
            "HD"
        ],
        "Skullcandy": [
            "Crusher",
            "Riff"
        ],
        "Boat": [
            "Rockerz",
            "Airdopes"
        ]
    },

    "Smartwatch": {
        "Apple": [
            "Apple Watch"
        ],
        "Samsung": [
            "Galaxy Watch"
        ],
        "Garmin": [
            "Vivoactive",
            "Forerunner"
        ],
        "Fitbit": [
            "Versa",
            "Charge"
        ],
        "Noise": [
            "ColorFit",
            "NoiseFit"
        ],
        "Boat": [
            "Wave",
            "Storm"
        ]
    },

    "Tablet": {
        "Apple": [
            "iPad",
            "iPad Air",
            "iPad Pro"
        ],
        "Samsung": [
            "Galaxy Tab"
        ],
        "Lenovo": [
            "Tab M",
            "Tab P"
        ],
        "Xiaomi": [
            "Redmi Pad",
            "Xiaomi Pad"
        ],
        "OnePlus": [
            "OnePlus Pad"
        ],
        "Realme": [
            "Realme Pad"
        ]
    },

    "Television": {
        "Samsung": [
            "Crystal UHD",
            "Neo QLED",
            "QLED"
        ],
        "LG": [
            "OLED",
            "NanoCell",
            "UHD"
        ],
        "Sony": [
            "Bravia"
        ],
        "OnePlus": [
            "OnePlus TV"
        ],
        "TCL": [
            "TCL QLED",
            "TCL Smart TV"
        ],
        "Mi": [
            "Mi TV"
        ]
    },

    "Camera": {
        "Canon": [
            "EOS",
            "PowerShot"
        ],
        "Nikon": [
            "Z",
            "D"
        ],
        "Sony": [
            "Alpha",
            "Cyber-shot"
        ],
        "Fujifilm": [
            "X-T",
            "X-S"
        ],
        "GoPro": [
            "HERO"
        ],
        "Panasonic": [
            "Lumix"
        ]
    },

    "Gaming": {
        "Sony": [
            "PlayStation 5",
            "PlayStation 4"
        ],
        "Microsoft": [
            "Xbox Series X",
            "Xbox Series S"
        ],
        "Nintendo": [
            "Nintendo Switch"
        ],
        "Asus": [
            "ROG Gaming"
        ],
        "Lenovo": [
            "Legion Gaming"
        ],
        "Acer": [
            "Nitro Gaming"
        ]
    },

    "Accessories": {
        "Apple": [
            "AirTag",
            "MagSafe",
            "USB-C Cable"
        ],
        "Samsung": [
            "Galaxy Charger",
            "Galaxy Cable"
        ],
        "JBL": [
            "Portable Speaker"
        ],
        "Boat": [
            "Charging Cable",
            "Power Bank"
        ],
        "Anker": [
            "PowerCore",
            "Nano Charger"
        ],
        "Logitech": [
            "Wireless Mouse",
            "Keyboard"
        ]
    },

    "Monitor": {
        "Samsung": [
            "Odyssey",
            "Smart Monitor"
        ],
        "LG": [
            "UltraGear",
            "UltraWide"
        ],
        "Dell": [
            "UltraSharp",
            "SE Series"
        ],
        "Acer": [
            "Nitro",
            "Predator"
        ],
        "Asus": [
            "ROG Swift",
            "TUF Gaming"
        ],
        "BenQ": [
            "GW Series",
            "MOBIUZ"
        ]
    }
}


# ==========================================
# PRICE RANGES
# ==========================================

price_ranges = {

    "Smartphone": (8000, 120000),
    "Laptop": (30000, 250000),
    "Headphones": (1000, 40000),
    "Smartwatch": (2000, 80000),
    "Tablet": (10000, 100000),
    "Television": (15000, 250000),
    "Camera": (20000, 300000),
    "Gaming": (15000, 150000),
    "Accessories": (500, 25000),
    "Monitor": (8000, 100000)
}


# ==========================================
# GENERATE PRODUCTS
# ==========================================

products = []

product_id = 1

for category, brands in catalog.items():

    category_count = 0

    while category_count < TOTAL_PER_CATEGORY:

        brand = random.choice(list(brands.keys()))

        model = random.choice(brands[brand])

        number = random.randint(100, 999)

        product_name = f"{model} {number}"

        # Avoid duplicate product names
        existing_names = [
            p["product_name"]
            for p in products
        ]

        if product_name in existing_names:
            continue

        min_price, max_price = price_ranges[category]

        price = random.randint(
            min_price // 100,
            max_price // 100
        ) * 100

        rating = round(
            random.uniform(3.5, 5.0),
            1
        )

        discount = random.randint(5, 30)

        stock = random.randint(5, 100)

        # ==================================
        # EXTRA DETAILS
        # ==================================

        ram = None
        storage = None
        color = random.choice([
            "Black",
            "White",
            "Blue",
            "Silver",
            "Gray"
        ])

        if category in [
            "Smartphone",
            "Tablet",
            "Laptop"
        ]:

            ram = random.choice([
                "4GB",
                "6GB",
                "8GB",
                "12GB",
                "16GB"
            ])

            storage = random.choice([
                "64GB",
                "128GB",
                "256GB",
                "512GB",
                "1TB"
            ])

        description = (
            f"{brand} {product_name} "
            f"{category.lower()} with modern design, "
            f"reliable performance and high quality."
        )

        products.append({

            "product_id": product_id,

            "product_name": product_name,

            "brand": brand,

            "category": category,

            "price": float(price),

            "discount": float(discount),

            "rating": rating,

            "stock": stock,

            "description": description,

            "ram": ram,

            "storage": storage,

            "color": color
        })

        product_id += 1

        category_count += 1


# ==========================================
# CREATE DATAFRAME
# ==========================================

df = pd.DataFrame(products)


# ==========================================
# SAVE CSV
# ==========================================

os.makedirs("data", exist_ok=True)

df.to_csv(
    OUTPUT_CSV,
    index=False
)


# ==========================================
# DISPLAY RESULTS
# ==========================================

print("=" * 60)
print("REALISTIC SHOPASSIST PRODUCT DATASET")
print("=" * 60)

print()

print(
    f"Total products: {len(df)}"
)

print()

print("Products by category:")

print(
    df["category"].value_counts()
    .sort_index()
    .to_string()
)

print()

print("Products by brand:")

print(
    df["brand"].value_counts()
    .sort_index()
    .to_string()
)

print()

print("Sample products:")

print(
    df[
        [
            "product_id",
            "product_name",
            "brand",
            "category",
            "price",
            "rating"
        ]
    ].head(15).to_string(index=False)
)

print()

print(
    f"Dataset saved to: {OUTPUT_CSV}"
)