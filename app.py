import os
import sys
import re
import html
import sqlite3
from datetime import datetime, timedelta

import streamlit as st


# ============================================================
# PATH SETUP
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(BASE_DIR, "src")
DATABASE_PATH = os.path.join(BASE_DIR, "database", "shopassist.db")

sys.path.insert(0, SRC_DIR)

# Several services use the relative path "database/shopassist.db",
# so always run from the project folder.
os.chdir(BASE_DIR)


# ============================================================
# BACKEND IMPORTS
# ============================================================

from chatbot import (
    load_intent_model,
    process_message,
    get_product_results
)

from cart_service import (
    add_to_cart,
    get_cart,
    remove_from_cart,
    clear_cart
)

from order_service import (
    create_order,
    get_user_orders,
    get_order_items,
    cancel_order
)

from product_service import (
    search_products,
    get_product_count
)

from entity_extractor import get_database_values


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="ShopAssist | AI Shopping Assistant",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CONSTANTS
# ============================================================

USER_ID = 1

PAGE_HOME = "🏠 Home"
PAGE_SHOP = "🛍️ Shop"
PAGE_CART = "🛒 Cart"
PAGE_ORDERS = "📦 Orders"

PAGES = [PAGE_HOME, PAGE_SHOP, PAGE_CART, PAGE_ORDERS]

PRODUCTS_PER_PAGE = 9

SORT_OPTIONS = {
    "Top rated": "rating",
    "Price: low to high": "price_low",
    "Price: high to low": "price_high",
    "Biggest discount": "discount"
}

STATUS_ICONS = {
    "Placed": "🕒",
    "Shipped": "🚚",
    "Delivered": "✅",
    "Cancelled": "❌"
}

CATEGORY_ICONS = {
    "Smartphone": "📱",
    "Laptop": "💻",
    "Headphones": "🎧",
    "Smartwatch": "⌚",
    "Tablet": "📲",
    "Television": "📺",
    "Camera": "📷",
    "Gaming": "🎮",
    "Accessories": "🔌",
    "Monitor": "🖥️"
}

STAT_ICONS = {
    "Products in catalog": ("🛍️", 0),
    "Items in your cart": ("🛒", 1),
    "Orders placed": ("📦", 2),
    "Total orders": ("🧾", 0),
    "Active orders": ("🚚", 2),
    "Cancelled": ("❌", 1)
}

QUICK_PROMPTS = [
    ("📱 Samsung phones", "Samsung phones"),
    ("💻 Laptops under ₹60000", "Laptops under ₹60000"),
    ("🛒 Show my cart", "Show my cart"),
    ("📦 Where is my order?", "Where is my order?")
]


# ============================================================
# CSS
# ============================================================

st.markdown(
    """
    <style>

    /* ========================================================
       MAIN PAGE
       ======================================================== */

    .stApp {
        background-color: #f6f7fb !important;
    }

    #MainMenu { visibility: hidden; }
    [data-testid="stHeader"] { background: transparent !important; }
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"] { visibility: hidden; }
    footer { visibility: hidden; }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1450px;
    }

    /* Labels / inputs in the main area stay readable */

    [data-testid="stMain"] [data-testid="stWidgetLabel"] p,
    [data-testid="stMain"] label p {
        color: #111827 !important;
        font-weight: 600 !important;
    }

    [data-testid="stMain"] input {
        color: #111827 !important;
        -webkit-text-fill-color: #111827 !important;
    }


    /* ========================================================
       SIDEBAR
       ======================================================== */

    section[data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #0f172a 0%,
            #1e1b4b 100%
        ) !important;
    }

    section[data-testid="stSidebar"] * {
        color: white !important;
    }

    section[data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.15) !important;
    }

    section[data-testid="stSidebar"] .stButton > button {
        background-color: rgba(255,255,255,0.08) !important;
        color: white !important;
        border: 1px solid rgba(255,255,255,0.15) !important;
        border-radius: 11px !important;
        font-weight: 700 !important;
    }

    section[data-testid="stSidebar"] .stButton > button:hover {
        background-color: #4f46e5 !important;
        border-color: #6366f1 !important;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label {
        padding: 6px 4px !important;
        font-weight: 600 !important;
    }

    .side-cart {
        background: rgba(255,255,255,0.08);
        border: 1px solid rgba(255,255,255,0.15);
        border-radius: 12px;
        padding: 12px 14px;
        font-size: 14px;
        line-height: 1.7;
    }


    /* ========================================================
       HERO
       ======================================================== */

    .st-key-hero {
        background: linear-gradient(
            135deg,
            #111827 0%,
            #312e81 52%,
            #4f46e5 100%
        ) !important;
        border-radius: 26px !important;
        padding: 30px 38px !important;
        margin-bottom: 20px !important;
        box-shadow: 0 18px 45px rgba(79,70,229,0.22) !important;
    }

    .st-key-hero h1 {
        color: white !important;
        font-size: 40px !important;
        font-weight: 800 !important;
    }

    .st-key-hero p {
        color: #dbeafe !important;
        font-size: 15px !important;
        line-height: 1.6 !important;
    }


    /* ========================================================
       PAGE HEADER + STAT CARDS
       ======================================================== */

    .page-header {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 20px;
        padding: 20px 26px;
        margin-bottom: 20px;
        box-shadow: 0 6px 20px rgba(15,23,42,0.05);
    }

    .ph-title {
        color: #111827 !important;
        font-size: 26px;
        font-weight: 800;
        line-height: 1.3;
    }

    .ph-sub {
        color: #64748b !important;
        font-size: 14px;
        margin-top: 4px;
    }

    .stat-card {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 18px;
        padding: 16px 20px;
        box-shadow: 0 6px 20px rgba(15,23,42,0.05);
        margin-bottom: 14px;
    }

    .stat-value {
        color: #111827 !important;
        font-size: 28px;
        font-weight: 800;
        line-height: 1.2;
    }

    .stat-label {
        color: #64748b !important;
        font-size: 13px;
        font-weight: 600;
    }

    .section-title {
        color: #111827 !important;
        font-size: 22px;
        font-weight: 800;
        margin: 18px 0 10px 0;
    }

    .muted {
        color: #64748b !important;
        font-size: 14px;
    }


    /* ========================================================
       WHITE CARDS (filters, cart items, summary, footer ...)
       ======================================================== */

    .st-key-footer,
    [class*="st-key-card_"],
    [class*="st-key-product_card_"] {

        background-color: #ffffff !important;
        border: 1px solid #dfe4ec !important;
        border-radius: 20px !important;
        color: #111827 !important;
        box-shadow: 0 8px 24px rgba(15,23,42,0.07) !important;
    }

    [class*="st-key-card_"],
    [class*="st-key-product_card_"] {
        padding: 16px !important;
    }

    .st-key-footer {
        margin-top: 30px !important;
        padding: 18px !important;
        text-align: center !important;
    }

    .st-key-footer p,
    .st-key-footer span {
        color: #111827 !important;
    }

    [class*="st-key-card_"] h1,
    [class*="st-key-card_"] h2,
    [class*="st-key-card_"] h3,
    [class*="st-key-card_"] h4,
    [class*="st-key-card_"] [data-testid="stMarkdownContainer"] p {
        color: #111827 !important;
    }

    [class*="st-key-card_"] [data-testid="stCaptionContainer"],
    [class*="st-key-card_"] [data-testid="stCaptionContainer"] p {
        color: #64748b !important;
    }

    .sum-row {
        display: flex;
        justify-content: space-between;
        color: #111827 !important;
        font-size: 15px;
        padding: 6px 0;
    }

    .sum-row.total {
        border-top: 1px solid #e5e7eb;
        margin-top: 8px;
        padding-top: 12px;
        font-size: 20px;
        font-weight: 800;
    }

    .sum-row span, .sum-row b {
        color: #111827 !important;
    }

    .item-name {
        color: #111827 !important;
        font-size: 17px;
        font-weight: 750;
    }

    .item-meta {
        color: #64748b !important;
        font-size: 13px;
    }

    .item-price {
        color: #111827 !important;
        font-size: 18px;
        font-weight: 800;
        text-align: right;
    }

    .badge-off {
        display: inline-block;
        background: #dcfce7;
        color: #166534 !important;
        padding: 4px 9px;
        border-radius: 8px;
        font-size: 12px;
        font-weight: 700;
    }

    .badge-status {
        display: inline-block;
        background: #eef2ff;
        color: #3730a3 !important;
        padding: 4px 10px;
        border-radius: 8px;
        font-size: 13px;
        font-weight: 700;
    }

    .badge-status.cancelled {
        background: #fee2e2;
        color: #b91c1c !important;
    }

    .items-table {
        width: 100%;
        border-collapse: collapse;
        margin: 8px 0 14px 0;
        font-size: 14px;
    }

    .items-table th {
        text-align: left;
        color: #64748b !important;
        font-weight: 700;
        padding: 8px 6px;
        border-bottom: 1px solid #e5e7eb;
    }

    .items-table td {
        color: #111827 !important;
        padding: 8px 6px;
        border-bottom: 1px solid #f1f5f9;
    }

    .items-table .num {
        text-align: right;
    }


    /* ========================================================
       EXPANDER (orders)
       ======================================================== */

    [data-testid="stExpander"] {
        background: #ffffff !important;
        border: 1px solid #dfe4ec !important;
        border-radius: 16px !important;
        margin-bottom: 10px !important;
    }

    [data-testid="stExpander"] summary p,
    [data-testid="stExpander"] summary span,
    [data-testid="stExpander"] [data-testid="stMarkdownContainer"] p {
        color: #111827 !important;
    }


    /* ========================================================
       CHAT
       ======================================================== */

    [data-testid="stChatMessage"] {
        background-color: white !important;
        border: 1px solid #e5e7eb !important;
        border-radius: 17px !important;
        margin-bottom: 10px !important;
        padding: 12px !important;
    }

    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] span,
    [data-testid="stChatMessageContent"],
    [data-testid="stChatMessageContent"] p,
    [data-testid="stChatMessageContent"] span {
        color: #111827 !important;
    }

    [data-testid="stChatMessage"] p {
        font-size: 14px !important;
        line-height: 1.6 !important;
    }

    [data-testid="stChatMessageContent"] {
        background-color: transparent !important;
    }

    [data-testid="stChatMessageContent"] h1,
    [data-testid="stChatMessageContent"] h2,
    [data-testid="stChatMessageContent"] h3,
    [data-testid="stChatMessageContent"] h4 {
        color: #111827 !important;
        font-size: 18px !important;
        font-weight: 700 !important;
        line-height: 1.5 !important;
        padding: 0 !important;
    }

    [data-testid="stChatInput"] {
        background-color: white !important;
        border-radius: 18px !important;
    }

    [data-testid="stChatInput"] textarea {
        color: #111827 !important;
        background-color: white !important;
        caret-color: #4f46e5 !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #64748b !important;
        opacity: 1 !important;
    }


    /* ========================================================
       GENERAL BUTTONS
       ======================================================== */

    .stButton > button {
        background-color: white !important;
        color: #111827 !important;
        border: 1px solid #e5e7eb !important;
        border-radius: 11px !important;
        font-weight: 700 !important;
        min-height: 40px !important;
    }

    .stButton > button:hover {
        border-color: #6366f1 !important;
        color: #4f46e5 !important;
    }

    .stButton > button:disabled {
        opacity: 0.5 !important;
    }


    /* ========================================================
       PRODUCT IMAGE AREA  (keyed container: imgbox_*)
       ======================================================== */

    [class*="st-key-imgbox_"] {
        background: #eef2f7 !important;
        border-radius: 18px !important;
        padding: 12px !important;
        margin-bottom: 8px !important;
        height: 280px !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
        justify-content: center !important;
        overflow: hidden !important;
        border: 1px solid #dbe2ea !important;
        box-sizing: border-box !important;
    }

    [class*="st-key-imgbox_"] > div {
        width: 100% !important;
    }

    [class*="st-key-imgbox_"] [data-testid="stImage"] {
        width: 100% !important;
        height: 250px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        overflow: hidden !important;
    }

    [class*="st-key-imgbox_"] [data-testid="stImage"] img {
        width: 100% !important;
        height: 250px !important;
        object-fit: contain !important;
        border-radius: 12px !important;
        display: block !important;
        background: #eef2f7 !important;
    }

    .product-image-box {
        background: #eef2f7 !important;
        border-radius: 18px !important;
        padding: 12px !important;
        margin-bottom: 16px !important;
        height: 280px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        overflow: hidden !important;
        border: 1px solid #dbe2ea !important;
        box-sizing: border-box !important;
    }

    .no-image-content {
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 8px !important;
        color: #64748b !important;
        font-size: 16px !important;
        font-weight: 600 !important;
    }

    .no-image-content span {
        color: #64748b !important;
    }


    /* ========================================================
       PRODUCT CARD TEXT
       ======================================================== */

    [class*="st-key-product_card_"] h1,
    [class*="st-key-product_card_"] h2,
    [class*="st-key-product_card_"] h3,
    [class*="st-key-product_card_"] h4 {
        color: #111827 !important;
        font-weight: 750 !important;
        font-size: 20px !important;
        line-height: 1.35 !important;
        padding: 4px 0 !important;
    }

    [class*="st-key-product_card_"] [data-testid="stMarkdownContainer"] p {
        color: #1f2937 !important;
        font-size: 14px !important;
        line-height: 1.5 !important;
    }

    [class*="st-key-product_card_"] [data-testid="stCaptionContainer"],
    [class*="st-key-product_card_"] [data-testid="stCaptionContainer"] p {
        color: #475569 !important;
    }

    [class*="st-key-product_card_"] [data-testid="stAlert"] p {
        font-weight: 700 !important;
    }


    /* ========================================================
       PRIMARY BUTTONS (add to cart, checkout)
       ======================================================== */

    [class*="st-key-product_card_"] .stButton > button,
    [class*="st-key-cta_"] .stButton > button {
        background: #4f46e5 !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 11px !important;
        font-weight: 700 !important;
        min-height: 42px !important;
    }

    [class*="st-key-product_card_"] .stButton > button span,
    [class*="st-key-product_card_"] .stButton > button p,
    [class*="st-key-cta_"] .stButton > button span,
    [class*="st-key-cta_"] .stButton > button p {
        color: #ffffff !important;
    }

    [class*="st-key-product_card_"] .stButton > button:hover,
    [class*="st-key-cta_"] .stButton > button:hover {
        background: #4338ca !important;
        color: #ffffff !important;
        box-shadow: 0 6px 15px rgba(79,70,229,0.25) !important;
    }

    [class*="st-key-product_card_"] .stButton > button:disabled {
        background: #cbd5e1 !important;
        box-shadow: none !important;
    }

    [class*="st-key-product_card_"] .stButton > button:disabled span,
    [class*="st-key-product_card_"] .stButton > button:disabled p {
        color: #64748b !important;
    }


    /* ========================================================
       DANGER BUTTONS (remove, clear, cancel)
       ======================================================== */

    [class*="st-key-danger_"] .stButton > button {
        background: #fee2e2 !important;
        color: #b91c1c !important;
        border: 1px solid #fecaca !important;
    }

    [class*="st-key-danger_"] .stButton > button span,
    [class*="st-key-danger_"] .stButton > button p {
        color: #b91c1c !important;
    }

    [class*="st-key-danger_"] .stButton > button:hover {
        background: #fecaca !important;
        border-color: #f87171 !important;
    }

    </style>
    """,
    unsafe_allow_html=True
)


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    .stApp, .stMarkdown, p, h1, h2, h3, h4, button, label, input, textarea {
        font-family: 'Inter', 'Segoe UI', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at 0% 0%, #eef2ff 0%, transparent 40%),
            radial-gradient(circle at 100% 0%, #fdf2f8 0%, transparent 35%),
            #f6f7fb !important;
    }


    /* ========================================================
       SIDEBAR  (dark blue panel - always visible)
       ======================================================== */

    section[data-testid="stSidebar"],
    section[data-testid="stSidebar"] > div,
    [data-testid="stSidebarContent"] {
        background: linear-gradient(
            180deg,
            #0b1226 0%,
            #1e1b4b 58%,
            #312e81 100%
        ) !important;
    }

    section[data-testid="stSidebar"] {
        border-right: 1px solid rgba(255,255,255,0.08) !important;
    }

    [data-testid="stSidebarHeader"] {
        background: transparent !important;
    }

    [data-testid="stExpandSidebarButton"],
    [data-testid="stSidebarCollapsedControl"] {
        visibility: visible !important;
    }

    .side-brand {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 6px 2px 14px 2px;
    }

    .brand-logo {
        width: 46px;
        height: 46px;
        border-radius: 14px;
        background: linear-gradient(135deg, #818cf8, #4f46e5);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
        box-shadow: 0 8px 20px rgba(79,70,229,0.45);
    }

    .brand-name {
        font-size: 21px;
        font-weight: 800;
        line-height: 1.1;
    }

    .brand-tag {
        font-size: 12px;
        opacity: 0.7;
    }

    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: rgba(34,197,94,0.14);
        border: 1px solid rgba(34,197,94,0.35);
        border-radius: 999px;
        padding: 6px 14px;
        font-size: 13px;
        font-weight: 600;
        margin-bottom: 6px;
    }

    .dot {
        width: 9px;
        height: 9px;
        border-radius: 50%;
        background: #22c55e;
        box-shadow: 0 0 0 0 rgba(34,197,94,0.7);
        animation: pulse 1.8s infinite;
    }

    @keyframes pulse {
        0%   { box-shadow: 0 0 0 0 rgba(34,197,94,0.6); }
        70%  { box-shadow: 0 0 0 8px rgba(34,197,94,0); }
        100% { box-shadow: 0 0 0 0 rgba(34,197,94,0); }
    }

    .side-label {
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        opacity: 0.55;
        margin: 18px 0 8px 2px;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] {
        gap: 6px !important;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label {
        background: rgba(255,255,255,0.06) !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        border-radius: 12px !important;
        padding: 10px 14px !important;
        width: 100% !important;
        transition: all 0.15s ease;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: rgba(255,255,255,0.14) !important;
        transform: translateX(3px);
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
        background: linear-gradient(135deg, #6366f1, #4f46e5) !important;
        border-color: transparent !important;
        box-shadow: 0 8px 20px rgba(79,70,229,0.4);
    }

    .side-cart {
        background: rgba(255,255,255,0.07);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 14px;
        padding: 14px 16px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    .side-cart .big {
        font-size: 20px;
        font-weight: 800;
    }

    .side-cart .small {
        font-size: 12px;
        opacity: 0.65;
    }

    .user-card {
        display: flex;
        align-items: center;
        gap: 12px;
        background: rgba(255,255,255,0.07);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 14px;
        padding: 12px 14px;
    }

    .avatar {
        width: 38px;
        height: 38px;
        border-radius: 50%;
        background: linear-gradient(135deg, #f472b6, #8b5cf6);
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
    }


    /* ========================================================
       HERO
       ======================================================== */

    .st-key-hero {
        position: relative;
        overflow: hidden;
        padding: 38px 44px !important;
    }

    .st-key-hero::before {
        content: "";
        position: absolute;
        right: -90px;
        top: -90px;
        width: 320px;
        height: 320px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(255,255,255,0.25), transparent 70%);
    }

    .st-key-hero::after {
        content: "";
        position: absolute;
        left: 35%;
        bottom: -140px;
        width: 340px;
        height: 340px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(244,114,182,0.30), transparent 70%);
    }

    .st-key-hero > * {
        position: relative;
        z-index: 1;
    }

    .hero-pill {
        display: inline-block;
        background: rgba(255,255,255,0.14);
        border: 1px solid rgba(255,255,255,0.3);
        padding: 5px 14px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.08em;
        color: #ffffff !important;
    }

    .st-key-hero h1 {
        font-size: 46px !important;
        letter-spacing: -0.02em;
    }

    .st-key-hero_shop .stButton > button {
        background: #ffffff !important;
        border: none !important;
        box-shadow: 0 8px 22px rgba(0,0,0,0.25) !important;
    }

    .st-key-hero_shop .stButton > button p,
    .st-key-hero_shop .stButton > button span {
        color: #4338ca !important;
        font-weight: 800 !important;
    }

    .st-key-hero_cart .stButton > button {
        background: rgba(255,255,255,0.14) !important;
        border: 1px solid rgba(255,255,255,0.4) !important;
    }

    .st-key-hero_cart .stButton > button p,
    .st-key-hero_cart .stButton > button span {
        color: #ffffff !important;
        font-weight: 700 !important;
    }


    /* ========================================================
       HEADERS, STATS, SECTIONS
       ======================================================== */

    .page-header {
        border-left: 6px solid #6366f1 !important;
        background: linear-gradient(90deg, #ffffff 60%, #f5f3ff 100%) !important;
    }

    .stat-card {
        display: flex;
        align-items: center;
        gap: 16px;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }

    .stat-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 14px 30px rgba(79,70,229,0.14);
    }

    .stat-icon {
        width: 52px;
        height: 52px;
        border-radius: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 26px;
        flex-shrink: 0;
    }

    .tone-0 { background: #e0e7ff; }
    .tone-1 { background: #fce7f3; }
    .tone-2 { background: #dcfce7; }

    .section-title {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 21px !important;
        letter-spacing: -0.01em;
    }

    .section-title::before {
        content: "";
        width: 5px;
        height: 22px;
        border-radius: 4px;
        background: linear-gradient(180deg, #6366f1, #ec4899);
    }


    /* ========================================================
       CATEGORY TILES + QUICK PROMPTS
       ======================================================== */

    [class*="st-key-cat_"] .stButton > button {
        min-height: 66px !important;
        border-radius: 16px !important;
        font-size: 15px !important;
        box-shadow: 0 6px 18px rgba(15,23,42,0.05) !important;
        transition: all 0.15s ease;
    }

    [class*="st-key-cat_"] .stButton > button:hover,
    [class*="st-key-prompt_"] .stButton > button:hover {
        transform: translateY(-3px);
        border-color: #818cf8 !important;
        background: #eef2ff !important;
        box-shadow: 0 12px 26px rgba(79,70,229,0.16) !important;
    }

    [class*="st-key-prompt_"] .stButton > button {
        border-radius: 14px !important;
        min-height: 48px !important;
        transition: all 0.15s ease;
    }


    /* ========================================================
       PRODUCT CARD
       ======================================================== */

    [class*="st-key-product_card_"] {
        transition: transform 0.18s ease, box-shadow 0.18s ease,
                    border-color 0.18s ease;
    }

    [class*="st-key-product_card_"]:hover {
        transform: translateY(-5px);
        border-color: #c7d2fe !important;
        box-shadow: 0 18px 38px rgba(79,70,229,0.18) !important;
    }

    .p-chips {
        display: flex;
        gap: 6px;
        flex-wrap: wrap;
        margin: 4px 0 8px 0;
    }

    .chip {
        background: #eef2ff;
        color: #4338ca !important;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        padding: 4px 10px;
        border-radius: 999px;
    }

    .chip-soft {
        background: #f1f5f9;
        color: #475569 !important;
    }

    .p-name {
        color: #111827 !important;
        font-size: 19px;
        font-weight: 800;
        line-height: 1.3;
        letter-spacing: -0.01em;
        margin-bottom: 10px;
    }

    .p-meta {
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
        margin-bottom: 10px;
    }

    .pill {
        font-size: 12.5px;
        font-weight: 700;
        padding: 5px 10px;
        border-radius: 999px;
    }

    .pill-amber { background: #fef3c7; color: #92400e !important; }
    .pill-green { background: #dcfce7; color: #166534 !important; }
    .pill-red   { background: #fee2e2; color: #b91c1c !important; }

    .p-price-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin: 4px 0 12px 0;
    }

    .p-price {
        color: #111827 !important;
        font-size: 27px;
        font-weight: 800;
        letter-spacing: -0.02em;
    }

    [class*="st-key-product_card_"] .stButton > button,
    [class*="st-key-cta_"] .stButton > button {
        background: linear-gradient(135deg, #6366f1, #4f46e5) !important;
    }

    [class*="st-key-product_card_"] .stButton > button:hover,
    [class*="st-key-cta_"] .stButton > button:hover {
        background: linear-gradient(135deg, #4f46e5, #4338ca) !important;
    }

    [class*="st-key-product_card_"] .stButton > button:disabled {
        background: #cbd5e1 !important;
    }


    /* ========================================================
       CHAT + MISC
       ======================================================== */

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        background-color: #eef2ff !important;
        border-color: #c7d2fe !important;
    }

    [data-testid="stChatInput"] {
        box-shadow: 0 8px 26px rgba(79,70,229,0.16) !important;
        border: 1px solid #c7d2fe !important;
    }

    .st-key-footer {
        background: linear-gradient(90deg, #ffffff, #f5f3ff) !important;
    }


    /* ========================================================
       TOP NAVIGATION BAR + BACK BUTTON
       ======================================================== */

    .st-key-topnav {
        background: #ffffff !important;
        border: 1px solid #e5e7eb !important;
        border-radius: 18px !important;
        padding: 8px 10px !important;
        margin-bottom: 18px !important;
        box-shadow: 0 8px 24px rgba(15,23,42,0.07) !important;
    }

    [class*="st-key-navtop_"] .stButton > button {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        border-radius: 12px !important;
        min-height: 44px !important;
    }

    [class*="st-key-navtop_"] .stButton > button:hover {
        background: #eef2ff !important;
    }

    [class*="st-key-navtop_active_"] .stButton > button {
        background: linear-gradient(135deg, #6366f1, #4f46e5) !important;
        box-shadow: 0 8px 20px rgba(79,70,229,0.35) !important;
    }

    [class*="st-key-navtop_active_"] .stButton > button p,
    [class*="st-key-navtop_active_"] .stButton > button span {
        color: #ffffff !important;
    }

    .st-key-back_home .stButton > button {
        background: #eef2ff !important;
        border: 1px solid #c7d2fe !important;
        border-radius: 999px !important;
        padding: 0 20px !important;
        margin-bottom: 8px;
    }

    .st-key-back_home .stButton > button p,
    .st-key-back_home .stButton > button span {
        color: #4338ca !important;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# STARTUP CHECKS
# ============================================================

if not os.path.exists(DATABASE_PATH):

    st.error(
        "Database not found. "
        f"Expected: {DATABASE_PATH}"
    )

    st.stop()


@st.cache_resource
def load_model():

    return load_intent_model()


try:

    model = load_model()

except SystemExit:

    st.error(
        "Intent model not found. "
        "Expected: models/intent_model.pkl"
    )

    st.stop()


# ============================================================
# CACHED LOOKUPS
# ============================================================

@st.cache_data(ttl=300)
def get_filter_options():

    brands, categories, _ = get_database_values()

    return sorted(brands), sorted(categories)


@st.cache_data(ttl=300)
def get_price_bounds():

    conn = sqlite3.connect(DATABASE_PATH)

    row = conn.execute(
        "SELECT MIN(price), MAX(price) FROM products"
    ).fetchone()

    conn.close()

    low = int(row[0] or 0) // 1000 * 1000

    high = -(-int(row[1] or 0) // 1000) * 1000

    if high <= low:

        high = low + 1000

    return low, high


# ============================================================
# SESSION STATE
# ============================================================

st.session_state.setdefault("messages", [])
st.session_state.setdefault("needs_reply", False)
st.session_state.setdefault("page", PAGE_HOME)
st.session_state.setdefault("shop_page", 1)


# ============================================================
# CALLBACKS (run before the page re-renders)
# ============================================================

def flash(kind, message):

    st.session_state.flash = (kind, message)


def cb_go_to(page):

    st.session_state.page = page


def cb_browse_category(category):

    st.session_state.shop_category = category

    st.session_state.page = PAGE_SHOP


def cb_add_to_cart(product_id, product_name):

    try:

        result = add_to_cart(
            user_id=USER_ID,
            product_id=int(product_id),
            quantity=1
        )

    except Exception as e:

        flash("error", f"Could not add {product_name}: {e}")

        return

    if isinstance(result, dict):

        if result.get("success"):

            flash(
                "success",
                f"{product_name} added to cart "
                f"(quantity: {result.get('quantity', 1)})"
            )

        else:

            flash(
                "error",
                result.get(
                    "message",
                    "Unable to add product to cart."
                )
            )

    else:

        flash("success", f"{product_name} added to cart")


def cb_remove_from_cart(product_id, product_name):

    result = remove_from_cart(USER_ID, int(product_id))

    flash(
        "success" if result.get("success") else "error",
        result.get("message", f"Removed {product_name}")
    )


def cb_clear_cart():

    result = clear_cart(USER_ID)

    flash("success", result.get("message", "Cart cleared."))


def cb_checkout():

    result = create_order(USER_ID)

    if result.get("success"):

        st.session_state.last_order = result

        flash(
            "success",
            f"Order #{result['order_id']} placed successfully!"
        )

    else:

        flash(
            "error",
            result.get("message", "Could not place order.")
        )


def cb_cancel_order(order_id):

    result = cancel_order(USER_ID, int(order_id))

    flash(
        "success" if result.get("success") else "error",
        result.get("message", "Could not cancel order.")
    )


def cb_queue_prompt(text):

    st.session_state.messages.append(
        {
            "role": "user",
            "content": text
        }
    )

    st.session_state.needs_reply = True


def cb_clear_chat():

    st.session_state.messages = []

    st.session_state.needs_reply = False


def cb_shop_page(delta):

    st.session_state.shop_page = max(
        1,
        st.session_state.shop_page + delta
    )


# ============================================================
# RESPONSE FORMATTER (display only)
# ============================================================
# A "---" / "===" line directly under text turns that text into a
# giant heading in Markdown, so a blank line is inserted first.
# Single line breaks are kept as real line breaks.

def format_response(text):

    if not isinstance(text, str):
        return text

    lines = text.split("\n")

    spaced = []

    for line in lines:

        stripped = line.strip()

        if (
            re.fullmatch(r"-{3,}|={3,}", stripped)
            and spaced
            and spaced[-1].strip() != ""
        ):
            spaced.append("")

        spaced.append(line)

    result = []

    in_code = False

    for i, line in enumerate(spaced):

        stripped = line.strip()

        if stripped.startswith("```"):
            in_code = not in_code

        next_line = (
            spaced[i + 1].strip()
            if i + 1 < len(spaced)
            else ""
        )

        if (
            not in_code
            and stripped
            and next_line
            and not stripped.startswith("|")
            and not stripped.startswith("```")
            and not next_line.startswith("```")
            and not line.endswith("  ")
        ):
            line = line + "  "

        result.append(line)

    return "\n".join(result)


# ============================================================
# SMALL UI HELPERS
# ============================================================

def esc(value):

    return html.escape(str(value if value is not None else ""))


def money(value):

    try:

        return f"₹{float(value):,.0f}"

    except Exception:

        return "₹0"


def page_header(icon, title, subtitle):

    st.markdown(
        f"""
        <div class="page-header">
            <div class="ph-title">{icon} {esc(title)}</div>
            <div class="ph-sub">{esc(subtitle)}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def stat_card(value, label):

    icon, tone = STAT_ICONS.get(label, ("✨", 0))

    st.markdown(
        f'<div class="stat-card">'
        f'<div class="stat-icon tone-{tone}">{icon}</div>'
        f'<div><div class="stat-value">{esc(value)}</div>'
        f'<div class="stat-label">{esc(label)}</div></div>'
        f'</div>',
        unsafe_allow_html=True
    )


def render_top_nav(current_page, cart_qty):

    nav_items = [
        (PAGE_HOME, "🏠 Home"),
        (PAGE_SHOP, "🛍️ Shop"),
        (
            PAGE_CART,
            f"🛒 Cart ({cart_qty})" if cart_qty else "🛒 Cart"
        ),
        (PAGE_ORDERS, "📦 Orders")
    ]

    with st.container(border=True, key="topnav"):

        nav_cols = st.columns([1, 1, 1, 1, 2], gap="small")

        for i, (page, label) in enumerate(nav_items):

            is_active = page == current_page

            with nav_cols[i]:

                st.button(
                    label,
                    key=(
                        f"navtop_active_{i}"
                        if is_active
                        else f"navtop_{i}"
                    ),
                    use_container_width=True,
                    on_click=cb_go_to,
                    args=(page,)
                )

    if current_page != PAGE_HOME:

        st.button(
            "⬅️ Back to Home",
            key="back_home",
            on_click=cb_go_to,
            args=(PAGE_HOME,)
        )


# ============================================================
# PRODUCT CARDS
# ============================================================

def render_product_card(product, key_prefix, index):

    product_id = product.get("product_id")

    product_name = product.get("product_name", "Unknown Product")

    brand = product.get("brand", "Unknown")

    category = product.get("category", "Unknown")

    price = product.get("price", 0)

    discount = product.get("discount", 0)

    rating = product.get("rating", 0)

    stock = product.get("stock", 0)

    image_url = product.get("image_url")

    with st.container(
        border=True,
        key=f"product_card_{key_prefix}_{index}"
    ):

        # ====================================================
        # PRODUCT PHOTO
        # ====================================================

        if image_url:

            image_url = str(image_url).strip()

            # Handle Markdown-style URLs: [0](https://example.com/a.jpg)

            markdown_match = re.search(
                r'\]\((https?://[^)]+)\)',
                image_url
            )

            if markdown_match:

                image_url = markdown_match.group(1)

            try:

                with st.container(
                    key=f"imgbox_{key_prefix}_{index}"
                ):

                    st.image(
                        image_url,
                        use_container_width=True
                    )

            except Exception:

                st.markdown(
                    """
                    <div class="product-image-box">
                        <div class="no-image-content">
                            <div style="font-size:40px;">📷</div>
                            <span>Image could not be loaded</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        else:

            st.markdown(
                """
                <div class="product-image-box">
                    <div class="no-image-content">
                        <div style="font-size:40px;">📷</div>
                        <span>No Image Available</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        # ====================================================
        # NAME / BRAND / CATEGORY
        # ====================================================

        st.markdown(
            f'<div class="p-chips">'
            f'<span class="chip">{esc(brand)}</span>'
            f'<span class="chip chip-soft">{esc(category)}</span>'
            f'</div>'
            f'<div class="p-name">{esc(product_name)}</div>',
            unsafe_allow_html=True
        )

        # ====================================================
        # RATING / STOCK / PRICE / DISCOUNT
        # ====================================================

        try:

            stock_value = int(stock)

        except Exception:

            stock_value = 0

        if stock_value > 0:

            stock_pill = (
                f'<span class="pill pill-green">'
                f'● {stock_value} in stock</span>'
            )

        else:

            stock_pill = (
                '<span class="pill pill-red">● Out of stock</span>'
            )

        discount_badge = (
            f'<span class="badge-off">🏷️ {esc(discount)}% OFF</span>'
            if discount
            else ""
        )

        st.markdown(
            f'<div class="p-meta">'
            f'<span class="pill pill-amber">⭐ {esc(rating)}/5</span>'
            f'{stock_pill}'
            f'</div>'
            f'<div class="p-price-row">'
            f'<span class="p-price">{money(price)}</span>'
            f'{discount_badge}'
            f'</div>',
            unsafe_allow_html=True
        )

        # ====================================================
        # ADD TO CART
        # ====================================================

        st.button(
            "🛒 Add to Cart",
            key=f"add_{key_prefix}_{product_id}_{index}",
            use_container_width=True,
            disabled=stock_value <= 0,
            on_click=cb_add_to_cart,
            args=(product_id, product_name)
        )


def render_product_grid(products, key_prefix, columns_count=3):

    columns = st.columns(columns_count, gap="medium")

    for index, product in enumerate(products):

        with columns[index % columns_count]:

            render_product_card(
                dict(product),
                key_prefix,
                index
            )


# ============================================================
# PAGE: HOME (CHAT)
# ============================================================

def page_home(cart_qty, order_count):

    # ========================================================
    # HERO
    # ========================================================

    with st.container(border=True, key="hero"):

        st.markdown(
            '<span class="hero-pill">✨ SMART SHOPPING EXPERIENCE</span>',
            unsafe_allow_html=True
        )

        st.title("🛍️ ShopAssist")

        st.write(
            "Your intelligent AI shopping assistant. "
            "Find products, manage your cart and track orders "
            "using natural language."
        )

        hb1, hb2, _ = st.columns([1.2, 1.2, 4])

        with hb1:

            st.button(
                "🛍️ Start shopping",
                key="hero_shop",
                use_container_width=True,
                on_click=cb_go_to,
                args=(PAGE_SHOP,)
            )

        with hb2:

            st.button(
                "🛒 View cart",
                key="hero_cart",
                use_container_width=True,
                on_click=cb_go_to,
                args=(PAGE_CART,)
            )

    # ========================================================
    # STATS
    # ========================================================

    s1, s2, s3 = st.columns(3, gap="medium")

    with s1:
        stat_card(f"{get_product_count():,}", "Products in catalog")

    with s2:
        stat_card(cart_qty, "Items in your cart")

    with s3:
        stat_card(order_count, "Orders placed")

    # ========================================================
    # BROWSE BY CATEGORY
    # ========================================================

    st.markdown(
        '<div class="section-title">Browse by category</div>',
        unsafe_allow_html=True
    )

    _, category_list = get_filter_options()

    category_cols = st.columns(5, gap="small")

    for i, category_name in enumerate(category_list):

        with category_cols[i % 5]:

            st.button(
                f"{CATEGORY_ICONS.get(category_name, '🛍️')}  "
                f"{category_name}",
                key=f"cat_{category_name}",
                use_container_width=True,
                on_click=cb_browse_category,
                args=(category_name,)
            )

    # ========================================================
    # QUICK PROMPTS
    # ========================================================

    st.markdown(
        '<div class="section-title">Try asking ShopAssist</div>',
        unsafe_allow_html=True
    )

    prompt_cols = st.columns(len(QUICK_PROMPTS), gap="medium")

    for i, (label, text) in enumerate(QUICK_PROMPTS):

        with prompt_cols[i]:

            st.button(
                label,
                key=f"prompt_{i}",
                use_container_width=True,
                on_click=cb_queue_prompt,
                args=(text,)
            )

    # ========================================================
    # CHAT
    # ========================================================

    st.markdown(
        '<div class="section-title">🤖 Chat with ShopAssist</div>',
        unsafe_allow_html=True
    )

    user_input = st.chat_input("🔎 What are you looking for?")

    if user_input:

        cb_queue_prompt(user_input)

        st.rerun()

    if not st.session_state.messages:

        with st.chat_message("assistant"):

            st.markdown(
                "Hi! 👋 I can find products, manage your cart "
                "and track your orders. What are you looking for?"
            )

    # ========================================================
    # HISTORY (messages + product cards)
    # ========================================================

    for msg_index, message in enumerate(st.session_state.messages):

        with st.chat_message(message["role"]):

            if message["role"] == "assistant":

                st.markdown(format_response(message["content"]))

            else:

                st.markdown(message["content"])

        products = message.get("products")

        if products:

            st.markdown(
                '<div class="section-title">'
                '🛍️ Recommended Products</div>',
                unsafe_allow_html=True
            )

            render_product_grid(products, f"chat{msg_index}")

    # ========================================================
    # GENERATE PENDING REPLY
    # ========================================================

    if st.session_state.needs_reply:

        last_user_message = st.session_state.messages[-1]["content"]

        with st.chat_message("assistant"):

            with st.spinner("ShopAssist is thinking..."):

                try:

                    response = process_message(
                        model,
                        USER_ID,
                        last_user_message
                    )

                except Exception as e:

                    response = (
                        "Sorry, something went wrong.\n\n"
                        f"Error: {e}"
                    )

                try:

                    products = [
                        dict(p)
                        for p in get_product_results(
                            model,
                            last_user_message
                        )
                    ]

                except Exception:

                    products = []

        # Product cards replace the long text list of products.

        if products and response.startswith("I found"):

            response = response.split("\n")[0]

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": response,
                "products": products
            }
        )

        st.session_state.needs_reply = False

        st.rerun()


# ============================================================
# PAGE: SHOP
# ============================================================

def page_shop():

    page_header(
        "🛍️",
        "Shop",
        "Browse the full catalog and filter by category, brand, "
        "price and rating."
    )

    brands, categories = get_filter_options()

    price_low, price_high = get_price_bounds()

    # ========================================================
    # FILTERS
    # ========================================================

    with st.container(border=True, key="card_filters"):

        f1, f2, f3, f4 = st.columns([2, 1, 1, 1])

        with f1:

            query = st.text_input(
                "Search",
                placeholder="Search by name or brand...",
                key="shop_query"
            ).strip().lower()

        with f2:

            category = st.selectbox(
                "Category",
                ["All"] + categories,
                key="shop_category"
            )

        with f3:

            brand = st.selectbox(
                "Brand",
                ["All"] + brands,
                key="shop_brand"
            )

        with f4:

            sort_label = st.selectbox(
                "Sort by",
                list(SORT_OPTIONS.keys()),
                key="shop_sort"
            )

        g1, g2, g3 = st.columns([2, 1, 1])

        with g1:

            price_range = st.slider(
                "Price range (₹)",
                min_value=price_low,
                max_value=price_high,
                value=(price_low, price_high),
                step=500,
                key="shop_price"
            )

        with g2:

            min_rating = st.selectbox(
                "Minimum rating",
                [0.0, 3.5, 4.0, 4.5],
                format_func=lambda r: "Any" if r == 0 else f"{r}+ ⭐",
                key="shop_rating"
            )

        with g3:

            in_stock_only = st.checkbox(
                "In stock only",
                value=False,
                key="shop_stock"
            )

    # ========================================================
    # SEARCH
    # ========================================================

    products = search_products(
        brand=None if brand == "All" else brand,
        category=None if category == "All" else category,
        min_price=price_range[0],
        max_price=price_range[1],
        min_rating=min_rating if min_rating > 0 else None,
        sort_by=SORT_OPTIONS[sort_label],
        limit=1000
    )

    products = [dict(p) for p in products]

    if query:

        products = [
            p for p in products
            if query in str(p["product_name"]).lower()
            or query in str(p["brand"]).lower()
        ]

    if in_stock_only:

        products = [
            p for p in products
            if (p["stock"] or 0) > 0
        ]

    # ========================================================
    # PAGINATION STATE
    # ========================================================

    signature = (
        query, category, brand, sort_label,
        price_range, min_rating, in_stock_only
    )

    if st.session_state.get("shop_signature") != signature:

        st.session_state.shop_signature = signature

        st.session_state.shop_page = 1

    total = len(products)

    total_pages = max(
        1,
        -(-total // PRODUCTS_PER_PAGE)
    )

    current = min(st.session_state.shop_page, total_pages)

    st.session_state.shop_page = current

    start = (current - 1) * PRODUCTS_PER_PAGE

    end = min(start + PRODUCTS_PER_PAGE, total)

    # ========================================================
    # RESULTS
    # ========================================================

    if total == 0:

        st.info(
            "No products match your filters. "
            "Try widening the price range or clearing a filter."
        )

        return

    st.markdown(
        f'<div class="muted">Showing {start + 1}–{end} '
        f'of {total} products</div>',
        unsafe_allow_html=True
    )

    st.write("")

    render_product_grid(products[start:end], "shop")

    # ========================================================
    # PAGINATION CONTROLS
    # ========================================================

    st.write("")

    p1, p2, p3 = st.columns([1, 2, 1])

    with p1:

        st.button(
            "⬅️ Previous",
            key="shop_prev",
            use_container_width=True,
            disabled=current <= 1,
            on_click=cb_shop_page,
            args=(-1,)
        )

    with p2:

        st.markdown(
            f'<div class="muted" style="text-align:center;'
            f'padding-top:8px;">Page {current} of {total_pages}</div>',
            unsafe_allow_html=True
        )

    with p3:

        st.button(
            "Next ➡️",
            key="shop_next",
            use_container_width=True,
            disabled=current >= total_pages,
            on_click=cb_shop_page,
            args=(1,)
        )


# ============================================================
# PAGE: CART
# ============================================================

def page_cart(cart_items, cart_qty, cart_total):

    page_header(
        "🛒",
        "Your Cart",
        "Review your items, then place your order."
    )

    last_order = st.session_state.pop("last_order", None)

    if last_order:

        st.success(
            f"🎉 Order #{last_order['order_id']} placed! "
            f"Total {money(last_order['total_amount'])} · "
            f"Expected delivery {last_order['expected_delivery']}"
        )

        st.button(
            "📦 View my orders",
            key="goto_orders_after_checkout",
            on_click=cb_go_to,
            args=(PAGE_ORDERS,)
        )

    if not cart_items:

        if not last_order:

            st.info("Your cart is empty.")

            st.button(
                "🛍️ Browse products",
                key="goto_shop_from_cart",
                on_click=cb_go_to,
                args=(PAGE_SHOP,)
            )

        return

    items_col, summary_col = st.columns([2.2, 1], gap="large")

    # ========================================================
    # ITEMS
    # ========================================================

    with items_col:

        for item in cart_items:

            pid = item["product_id"]

            with st.container(
                border=True,
                key=f"card_cartitem_{pid}"
            ):

                info_col, price_col = st.columns([3, 1.4])

                with info_col:

                    discount_badge = (
                        f'<span class="badge-off">'
                        f'🏷️ {esc(item["discount"])}% OFF</span>'
                        if item.get("discount")
                        else ""
                    )

                    st.markdown(
                        f"""
                        <div class="item-name">
                            {esc(item["product_name"])}
                        </div>
                        <div class="item-meta">
                            {esc(item["brand"])} ·
                            ⭐ {esc(item["rating"])}/5 ·
                            {money(item["price"])} each
                        </div>
                        <div style="margin-top:6px;">{discount_badge}</div>
                        """,
                        unsafe_allow_html=True
                    )

                with price_col:

                    st.markdown(
                        f"""
                        <div class="item-meta" style="text-align:right;">
                            Qty {item["quantity"]}
                        </div>
                        <div class="item-price">
                            {money(item["subtotal"])}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                b1, b2, b3 = st.columns([1, 1, 2])

                with b1:

                    st.button(
                        "➕ Add one",
                        key=f"cart_add_{pid}",
                        use_container_width=True,
                        on_click=cb_add_to_cart,
                        args=(pid, item["product_name"])
                    )

                with b2:

                    st.button(
                        "🗑️ Remove",
                        key=f"danger_remove_{pid}",
                        use_container_width=True,
                        on_click=cb_remove_from_cart,
                        args=(pid, item["product_name"])
                    )

    # ========================================================
    # SUMMARY
    # ========================================================

    with summary_col:

        delivery = (
            datetime.now() + timedelta(days=5)
        ).strftime("%d %b %Y")

        with st.container(border=True, key="card_summary"):

            st.markdown(
                '<div class="item-name">Order Summary</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                f"""
                <div class="sum-row">
                    <span>Items ({cart_qty})</span>
                    <b>{money(cart_total)}</b>
                </div>
                <div class="sum-row">
                    <span>Delivery</span>
                    <b>Free</b>
                </div>
                <div class="sum-row">
                    <span>Estimated arrival</span>
                    <b>{delivery}</b>
                </div>
                <div class="sum-row total">
                    <span>Total</span>
                    <b>{money(cart_total)}</b>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.button(
                "✅ Place Order",
                key="cta_checkout",
                use_container_width=True,
                on_click=cb_checkout
            )

            st.button(
                "🗑️ Clear Cart",
                key="danger_clear_cart",
                use_container_width=True,
                on_click=cb_clear_cart
            )


# ============================================================
# PAGE: ORDERS
# ============================================================

def page_orders():

    page_header(
        "📦",
        "My Orders",
        "Track your orders and cancel them if you change your mind."
    )

    orders = get_user_orders(USER_ID)

    if not orders:

        st.info("You haven't placed any orders yet.")

        st.button(
            "🛍️ Start shopping",
            key="goto_shop_from_orders",
            on_click=cb_go_to,
            args=(PAGE_SHOP,)
        )

        return

    active = sum(1 for o in orders if o["status"] != "Cancelled")

    cancelled = len(orders) - active

    s1, s2, s3 = st.columns(3, gap="medium")

    with s1:
        stat_card(len(orders), "Total orders")

    with s2:
        stat_card(active, "Active orders")

    with s3:
        stat_card(cancelled, "Cancelled")

    for order in orders:

        order_id = order["order_id"]

        status = order["status"] or "Placed"

        icon = STATUS_ICONS.get(status, "📦")

        title = (
            f"{icon} Order #{order_id}  ·  {status}  ·  "
            f"{money(order['total_amount'])}"
        )

        with st.expander(title):

            status_class = (
                "badge-status cancelled"
                if status == "Cancelled"
                else "badge-status"
            )

            st.markdown(
                f"""
                <div style="margin-bottom:10px;">
                    <span class="{status_class}">{icon} {esc(status)}</span>
                    &nbsp;
                    <span class="item-meta">
                        Placed {esc(str(order["order_date"])[:16])} ·
                        Expected delivery {esc(order["expected_delivery"])}
                    </span>
                </div>
                """,
                unsafe_allow_html=True
            )

            items = get_order_items(order_id)

            rows = "".join(
                f"""
                <tr>
                    <td>{esc(i["product_name"])}</td>
                    <td>{esc(i["brand"])}</td>
                    <td class="num">{i["quantity"]}</td>
                    <td class="num">{money(i["price"])}</td>
                    <td class="num">{money(i["price"] * i["quantity"])}</td>
                </tr>
                """
                for i in items
            )

            st.markdown(
                f"""
                <table class="items-table">
                    <thead>
                        <tr>
                            <th>Product</th>
                            <th>Brand</th>
                            <th class="num">Qty</th>
                            <th class="num">Price</th>
                            <th class="num">Subtotal</th>
                        </tr>
                    </thead>
                    <tbody>{rows}</tbody>
                </table>
                <div class="item-price">
                    Total: {money(order["total_amount"])}
                </div>
                """,
                unsafe_allow_html=True
            )

            if status != "Cancelled":

                st.button(
                    "❌ Cancel this order",
                    key=f"danger_cancel_{order_id}",
                    on_click=cb_cancel_order,
                    args=(order_id,)
                )


# ============================================================
# FLASH MESSAGES (set by callbacks)
# ============================================================

flash_message = st.session_state.pop("flash", None)

if flash_message:

    kind, text = flash_message

    st.toast(text, icon="✅" if kind == "success" else "⚠️")


# ============================================================
# SHARED DATA (computed after callbacks have run)
# ============================================================

cart_items = get_cart(USER_ID)

cart_qty = sum(item["quantity"] for item in cart_items)

cart_total = sum(item["subtotal"] for item in cart_items)

order_count = len(get_user_orders(USER_ID))


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        '<div class="side-brand">'
        '<div class="brand-logo">🛍️</div>'
        '<div><div class="brand-name">ShopAssist</div>'
        '<div class="brand-tag">AI-powered shopping companion</div></div>'
        '</div>'
        '<div class="status-pill"><span class="dot"></span>'
        'AI Assistant Online</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="side-label">Navigate</div>',
        unsafe_allow_html=True
    )

    st.radio(
        "Navigation",
        PAGES,
        key="page",
        label_visibility="collapsed",
        format_func=lambda p: (
            f"{p}  ({cart_qty})"
            if p == PAGE_CART and cart_qty
            else p
        )
    )

    st.markdown(
        '<div class="side-label">Your cart</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="side-cart">'
        f'<div><div class="big">{money(cart_total)}</div>'
        f'<div class="small">{cart_qty} item(s) in cart</div></div>'
        f'<div style="font-size:28px;">🛒</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="side-label">Account</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="user-card">'
        f'<div class="avatar">D</div>'
        f'<div><div style="font-weight:700;">Demo User</div>'
        f'<div class="small" style="font-size:12px;opacity:0.65;">'
        f'User ID: {USER_ID}</div></div>'
        f'</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.button(
        "🗑️ Clear Chat",
        key="clear_chat",
        use_container_width=True,
        on_click=cb_clear_chat
    )


# ============================================================
# ROUTER
# ============================================================

current_page = st.session_state.page

render_top_nav(current_page, cart_qty)

if current_page == PAGE_HOME:

    page_home(cart_qty, order_count)

elif current_page == PAGE_SHOP:

    page_shop()

elif current_page == PAGE_CART:

    page_cart(cart_items, cart_qty, cart_total)

elif current_page == PAGE_ORDERS:

    page_orders()


# ============================================================
# FOOTER
# ============================================================

with st.container(border=True, key="footer"):

    st.markdown(
        "🛍️ **ShopAssist**  •  "
        "AI-powered shopping assistant  •  "
        "Smart · Simple · Personal"
    )