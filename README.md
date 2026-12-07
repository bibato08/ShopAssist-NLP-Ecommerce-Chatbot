
# 🛍️ ShopAssist – NLP-Based E-commerce Customer Chatbot

ShopAssist is an AI-powered e-commerce chatbot designed to improve the online shopping experience through Natural Language Processing (NLP) and Machine Learning.

It allows users to interact with an online shopping system using natural language, search for products, receive recommendations, filter products based on their requirements, and perform shopping-related activities through a conversational interface.

---

## 🚀 Project Overview

Traditional e-commerce platforms require users to navigate multiple pages and apply filters manually to find products.

ShopAssist simplifies this process by providing an intelligent chatbot that understands customer queries and responds with relevant product information.

The system uses NLP techniques and a Machine Learning-based intent classification model to understand user requests and provide appropriate responses.

## ✨ Key Features

- **Natural Language Understanding:** Understands customer queries using NLP techniques.
- **Intent Classification:** Identifies customer intentions using a trained Machine Learning model.
- **Entity Extraction:** Extracts important information such as product names, brands, categories, and quantities.
- **Smart Product Search:** Searches products based on customer requirements.
- **Product Filtering:** Filters products by brand, category, and price range.
- **Product Recommendations:** Displays relevant products based on user queries.
- **Shopping Cart Management:** Supports adding, removing, and viewing cart items.
- **Order Management:** Handles order-related customer queries.
- **Interactive Interface:** Provides a user-friendly chatbot interface using Streamlit.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| NLP | Text preprocessing and query understanding |
| TF-IDF | Text feature extraction |
| Logistic Regression | Intent classification |
| Scikit-learn | Machine Learning implementation |
| SQLite | Product and customer data management |
| Pandas | Data manipulation |
| Streamlit | Interactive web application |

## 🧠 NLP and Machine Learning Implementation

ShopAssist uses a Machine Learning pipeline to understand customer queries.

### 1. Text Preprocessing
Customer queries are processed before being passed to the classification model.

### 2. TF-IDF Vectorization
TF-IDF converts text data into numerical features that can be used by the Machine Learning model.

### 3. Intent Classification
A Logistic Regression classifier predicts the intent behind each customer query.

Some supported intents include:

- Greeting
- Product Search
- Brand Search
- Category Search
- Product Filtering
- Product Recommendation
- Add to Cart
- Remove from Cart
- View Cart
- Order Status
- Cancel Order

### 4. Entity Extraction
The entity extraction component identifies important information from customer queries, such as product names, brands, categories, prices, and quantities.

### 5. Response Generation
Based on the predicted intent and extracted entities, the application performs the appropriate operation and generates a relevant response.

## 📊 Model Performance

The intent classification model was trained and evaluated using an expanded intent dataset.

| Metric | Result |
|---|---|
| Algorithm | Logistic Regression |
| Feature Extraction | TF-IDF |
| Dataset | Expanded Intent Dataset |
| Accuracy | 82.8% |

*Accuracy represents the evaluation result obtained during model testing.*

## 🏗️ Project Architecture

```text
                 Customer
                     |
                     v
              Streamlit UI
                     |
                     v
              User Query
                     |
                     v
             Text Preprocessing
                     |
                     v
              TF-IDF Vectorizer
                     |
                     v
             Intent Classification
              (Logistic Regression)
                     |
                     v
               Entity Extraction
                     |
                     v
              Intent Processing
                     |
           +---------+---------+
           |                   |
           v                   v
      Product Service      Cart / Order
           |                   |
           +---------+---------+
                     |
                     v
                SQLite DB
                     |
                     v
             Chatbot Response
                     |
                     v
                Customer
```

## 📁 Project Structure

```text
ShopAssist/
│
├── app.py
│
├── database/
│   ├── setup.py
│   └── load_products.py
│
├── models/
│   └── intent_model.pkl
│
├── src/
│   ├── chatbot.py
│   ├── entity_extractor.py
│   ├── product_service.py
│   ├── cart_service.py
│   └── order_service.py
│
├── data/
│   ├── intents.csv
│   ├── intents_expanded.csv
│   ├── products.csv
│   └── generate_products.py
│
├── tests/
│
├── requirements.txt
├── README.md
└── .gitignore
```

*The structure above is a suggested layout. Adjust filenames to match the files actually uploaded to your repository.*

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/ShopAssist-NLP-Ecommerce-Chatbot.git
```

### 2. Navigate to the Project Folder

```bash
cd ShopAssist-NLP-Ecommerce-Chatbot
```

### 3. Create a Virtual Environment

```bash
python -m venv shopassist
```

Activate the environment:

**Windows:**

```bash
shopassist\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Initialize the Database

Run the database setup script:

```bash
python database/setup.py
```

If your project includes a separate product import script, run it after database initialization:

```bash
python database/load_products.py
```

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🔮 Future Improvements

- Integrate Large Language Models (LLMs) for more natural conversations.
- Implement Retrieval-Augmented Generation (RAG) for knowledge-based responses.
- Improve intent classification using advanced NLP models.
- Add personalized product recommendations.
- Improve conversational memory and context handling.
- Deploy the application on a cloud platform.

## 🎯 Learning Outcomes

Through this project, I gained practical experience in:

- Natural Language Processing and text preprocessing.
- Machine Learning model development and evaluation.
- Intent classification and entity extraction.
- Database integration using SQLite.
- Building interactive applications using Streamlit.
- Integrating NLP and Machine Learning into a real-world application.

⭐ If you find this project interesting, feel free to explore the repository!
