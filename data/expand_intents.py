import pandas as pd
import random

INPUT_FILE = "data/intents.csv"
OUTPUT_FILE = "data/intents_expanded.csv"

random.seed(42)

df = pd.read_csv(INPUT_FILE)

additional_examples = {

    "greeting": [
        "hello shopassist",
        "hey shop assistant",
        "hi there",
        "hello there",
        "hey shopassist",
        "good afternoon",
        "good night",
        "hello I need help",
        "hey I need something",
        "can you help me",
        "hi can you help me",
        "hello can you help me",
        "hey what can you do",
        "hi assistant",
        "hello assistant",
    ],

    "product_search": [
        "show me some items",
        "show me products to buy",
        "what items are available",
        "browse the products",
        "let me browse products",
        "show available items",
        "what items can I purchase",
        "what do you have for sale",
        "show me what you have",
        "I want to browse",
        "I want to see your products",
        "show your available items",
        "give me some products",
        "find some products for me",
        "I want to shop",
    ],

    "product_filter": [
        "find phones below 15000",
        "show smartphones under 25000",
        "laptops below 70000",
        "find laptops under 80000",
        "phones cheaper than 20000",
        "show tablets below 40000",
        "headphones below 10000",
        "find watches under 15000",
        "show cameras below 50000",
        "find monitors under 30000",
        "I need a smartphone below 30000",
        "find a laptop less than 60000",
        "show products cheaper than 20000",
        "products below 5000",
        "find something under 10000",
    ],

    "brand_search": [
        "find Samsung",
        "show Samsung products",
        "I want Samsung products",
        "find Apple products",
        "show OnePlus products",
        "find OnePlus phones",
        "show Xiaomi phones",
        "find Xiaomi products",
        "show Realme phones",
        "find Motorola phones",
        "show Sony products",
        "find Sony products",
        "show Oppo phones",
        "find Oppo products",
        "I want Apple products",
    ],

    "category_search": [
        "show me phones",
        "find smartphones",
        "I want smartphones",
        "show mobile phones",
        "find laptops",
        "I want headphones",
        "find tablets",
        "show smartwatches",
        "find cameras",
        "show monitors",
        "find televisions",
        "show gaming products",
        "I want a smartwatch",
        "I need headphones",
        "I need a tablet",
    ],

    "product_details": [
        "show me the product details",
        "tell me about this product",
        "what are the specifications",
        "show specifications",
        "what are the features",
        "tell me the features",
        "give me more information",
        "give me information about this",
        "what are the product specifications",
        "show product information",
        "I want to know more about this",
        "tell me everything about this product",
        "what are the details",
        "show me more details",
        "give me product specifications",
    ],

    "price_search": [
        "how much is this",
        "what is the cost",
        "tell me the cost",
        "how expensive is this",
        "what is the price of this",
        "how much does this product cost",
        "tell me how much this costs",
        "show product price",
        "what price is this",
        "what does this item cost",
        "how much will this cost",
        "tell me its price",
        "give me the price",
        "what is this item's price",
        "show me how much it costs",
    ],

    "best_product": [
        "which product is rated highest",
        "show the highest rated product",
        "which phone is rated highest",
        "find the best rated phone",
        "find the best rated laptop",
        "which laptop is rated highest",
        "what is the top rated product",
        "show the top product",
        "which one has the highest rating",
        "find the product with the best rating",
        "which product has the highest rating",
        "what is your best rated product",
        "show me the highest rated item",
        "which phone has the highest rating",
        "which laptop has the best rating",
    ],

    "compare_products": [
        "compare two products",
        "compare these items",
        "compare the phones",
        "compare the laptops",
        "compare two smartphones",
        "compare these products for me",
        "show me a comparison",
        "I want a product comparison",
        "compare these two",
        "compare the two products",
        "how are these products different",
        "what is the difference between these products",
        "compare Samsung and OnePlus",
        "compare Apple and Samsung",
        "compare two phones",
    ],

    "recommend_product": [
        "recommend something for me",
        "what should I buy",
        "help me choose a product",
        "help me choose a phone",
        "help me choose a laptop",
        "suggest something good",
        "give me a product suggestion",
        "which product do you recommend",
        "what would you recommend",
        "suggest a phone for me",
        "suggest a laptop for me",
        "recommend a good smartphone",
        "recommend something good",
        "can you suggest a product",
        "help me find a good product",
    ],

    "add_to_cart": [
        "add this item to my cart",
        "put this product in my cart",
        "add this to cart",
        "I want to add this",
        "add the item",
        "put this in cart",
        "add this product to shopping cart",
        "add this item",
        "I want to put this in my cart",
        "add it to cart",
        "add that product to my cart",
        "put that item in my cart",
        "I want to add this product",
        "add the product",
        "add this for me",
    ],

    "remove_from_cart": [
        "remove this item from my cart",
        "remove this product from cart",
        "take this item out of my cart",
        "take this product out",
        "I want to remove this",
        "please remove this item",
        "please remove this product",
        "delete this item from my cart",
        "delete this product from cart",
        "remove that product",
        "remove that item",
        "take that out of my cart",
        "I don't need this anymore",
        "I changed my mind about this product",
        "remove it from cart",
    ],

    "view_cart": [
        "show cart",
        "open my shopping cart",
        "display my cart",
        "let me see my cart",
        "what items are in my cart",
        "show everything in my cart",
        "show my shopping cart",
        "check my shopping cart",
        "view shopping cart",
        "I want to see my cart",
        "show cart contents",
        "what have I added to cart",
        "show the items I selected",
        "what did I put in my cart",
        "display cart contents",
    ],

    "cart_total": [
        "calculate the total",
        "what is my shopping total",
        "how much is everything in the cart",
        "tell me the cart amount",
        "what is my total bill",
        "how much is my total bill",
        "calculate my shopping total",
        "what is the total cost",
        "tell me the total cost",
        "how much do all these items cost",
        "what is my final amount",
        "show the total amount",
        "what will I have to pay",
        "calculate the amount",
        "what is my cart value",
    ],

    "place_order": [
        "I want to place an order",
        "place the order now",
        "complete my order",
        "finish my purchase",
        "buy the products in my cart",
        "purchase the items",
        "I want to buy everything",
        "confirm my purchase",
        "confirm the order",
        "complete checkout",
        "finish checkout",
        "proceed with my order",
        "I am ready to order",
        "order the items",
        "buy my cart items",
    ],

    "order_status": [
        "track my order",
        "track my package",
        "where is my package",
        "where is my purchase",
        "check package status",
        "check delivery status",
        "when will my order arrive",
        "when will my package arrive",
        "is my order shipped",
        "has my package been shipped",
        "show my delivery status",
        "what is happening with my order",
        "tell me about my delivery",
        "check my delivery",
        "where is my shipment",
    ],

    "cancel_order": [
        "I want to cancel my purchase",
        "cancel my purchase",
        "please cancel the order",
        "I need to cancel my order",
        "stop my order",
        "cancel this order",
        "remove my order",
        "I don't want this order",
        "I changed my mind about the order",
        "can you cancel the purchase",
        "cancel the purchase for me",
        "please stop my order",
        "I want to stop the order",
        "cancel my recent order",
        "I need to cancel this",
    ],

    "help": [
        "I need assistance",
        "can you help me",
        "I need some help",
        "tell me how this works",
        "how can I use this",
        "what can I ask",
        "what can I search for",
        "how do I shop here",
        "how do I find products",
        "how can you help",
        "give me some help",
        "I need help using the chatbot",
        "explain how this works",
        "what commands can I use",
        "show me what I can do",
    ],

    "goodbye": [
        "bye for now",
        "goodbye shopassist",
        "see you soon",
        "talk later",
        "I will come back later",
        "thanks goodbye",
        "okay bye",
        "bye assistant",
        "see you next time",
        "I am done",
        "I am finished",
        "that's enough",
        "thanks that's all",
        "have a nice day",
        "goodbye for now",
    ]
}


# Add new examples
new_rows = []

for intent, examples in additional_examples.items():
    for text in examples:
        new_rows.append({
            "intent": intent,
            "text": text
        })

new_df = pd.DataFrame(new_rows)

# Combine original + additional examples
combined_df = pd.concat(
    [df, new_df],
    ignore_index=True
)

# Remove exact duplicates
combined_df = combined_df.drop_duplicates(
    subset=["intent", "text"]
)

# Shuffle dataset
combined_df = combined_df.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)

# Save
combined_df.to_csv(
    OUTPUT_FILE,
    index=False
)

print("=" * 60)
print("EXPANDED INTENT DATASET")
print("=" * 60)

print(f"\nOriginal examples: {len(df)}")
print(f"Additional examples: {len(new_df)}")
print(f"Final examples: {len(combined_df)}")

print("\nExamples per intent:")

print(
    combined_df["intent"]
    .value_counts()
    .sort_index()
)

print(f"\nSaved to: {OUTPUT_FILE}")