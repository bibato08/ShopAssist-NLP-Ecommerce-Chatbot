import joblib


MODEL_PATH = "models/intent_model.pkl"

model = joblib.load(MODEL_PATH)


CONFIDENCE_THRESHOLD = 0.40


print("=" * 60)
print("SHOPASSIST INTENT MODEL TEST")
print("=" * 60)


test_sentences = [
    "Hi there",
    "I need a mobile phone below 18000",
    "show me Samsung phones",
    "find me some laptops",
    "which phone has the highest rating",
    "tell me about this product",
    "how much does this phone cost",
    "compare these two phones",
    "recommend a good smartphone",
    "put this phone in my cart",
    "remove this item from my cart",
    "show me my cart",
    "what is my total amount",
    "I want to checkout",
    "where is my package",
    "I want to cancel my order",
    "what can you help me with",
    "goodbye"
]


for sentence in test_sentences:

    probabilities = model.predict_proba([sentence])[0]

    best_index = probabilities.argmax()

    predicted_intent = model.classes_[best_index]

    confidence = probabilities[best_index]


    print("\nUser:", sentence)

    print(
        "Predicted intent:",
        predicted_intent
    )

    print(
        f"Confidence: {confidence:.2%}"
    )


    if confidence >= CONFIDENCE_THRESHOLD:

        print("Decision: ACCEPT")

    else:

        print("Decision: NEED CLARIFICATION")


print("\n" + "=" * 60)
print("TEST COMPLETED")
print("=" * 60)