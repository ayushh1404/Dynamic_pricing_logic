# fashion_pricing/src/data/generate_dummy_data.py

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

def generate_dummy_data(num_products):
    # ------------------------------
    # Create data/raw folder if not exists
    # ------------------------------
    os.makedirs("data/raw", exist_ok=True)

    # ------------------------------
    # 1️⃣ Product Catalog
    # ------------------------------
    
    categories = ["Shirts", "T-Shirts", "Jeans", "Pants", "Tops", "Sweaters"]
    brands = ["RGOLD", "H&M", "Zara", "Forever21", "Uniqlo"]
    seasons = ["Summer", "Winter", "Spring", "Autumn"]

    # Generate cost_price first, then derive base_price
    cost_price = np.random.randint(200, 2000, num_products)
    margin_pct = np.random.uniform(0.2, 0.6, num_products)  # 20%–60% markup
    base_price = (cost_price * (1 + margin_pct)).astype(int)

    product_data = {
        "product_id": [f"P{str(i).zfill(5)}" for i in range(1, num_products+1)],
        "product_name": [f"Product_{i}" for i in range(1, num_products+1)],
        "category": np.random.choice(categories, num_products),
        "brand": np.random.choice(brands, num_products),
        "cost_price": cost_price,
        "base_price": base_price,
        "season": np.random.choice(seasons, num_products),
        "launch_date": [datetime(2023,1,1) + timedelta(days=random.randint(0, 365*2)) for _ in range(num_products)]
    }

    df_products = pd.DataFrame(product_data)

    # ------------------------------
    # 2️⃣ Inventory
    # ------------------------------
    inventory_data = {
        "product_id": df_products["product_id"],
        "current_stock": np.random.randint(0, 500, num_products),
        "sold_units_last_week": np.random.randint(0, 100, num_products),
        "days_in_inventory": np.random.randint(1, 180, num_products)
    }

    df_inventory = pd.DataFrame(inventory_data)

    # ------------------------------
    # 3️⃣ Customer Behavior
    # ------------------------------
    customer_data = {
        "product_id": df_products["product_id"],
        "page_views": np.random.randint(50, 2000, num_products),
        "add_to_cart": np.random.randint(5, 500, num_products),
        "purchases": np.random.randint(0, 200, num_products),
        "wishlist_adds": np.random.randint(0, 300, num_products)
    }

    df_customer = pd.DataFrame(customer_data)

    # ------------------------------
    # 4️⃣ Competitor Pricing
    # ------------------------------
    competitors = ["H&M", "Zara", "Uniqlo", "Forever21", "RGOLD"]
    competitor_data = {
        "product_id": df_products["product_id"],
        "competitor": np.random.choice(competitors, num_products),
        "competitor_price": df_products["base_price"] * np.random.uniform(0.8, 1.2, num_products)  # ±20%
    }

    df_competitor = pd.DataFrame(competitor_data)

    # ------------------------------
    # 5️⃣ Historical Sales
    # ------------------------------
    dates = [datetime(2025, 1, 1) + timedelta(days=i) for i in range(60)]
    sales_records = []

    for pid, base in zip(df_products["product_id"], df_products["base_price"]):
        num_days = np.random.randint(10, 30)
        sampled_dates = np.random.choice(dates, num_days, replace=False)
        for d in sampled_dates:
            sales_records.append({
                "product_id": pid,
                "date": d,
                "units_sold": np.random.randint(0, 50),
                "price": base * np.random.uniform(0.8, 1.2),  # price fluctuates ±20%
                "discount": np.random.randint(0, 40)
            })

    df_sales = pd.DataFrame(sales_records)

    # ------------------------------
    # Save CSVs
    # ------------------------------
    df_products.to_csv("data/raw/product_catalog.csv", index=False)
    df_inventory.to_csv("data/raw/inventory.csv", index=False)
    df_customer.to_csv("data/raw/customer_behavior.csv", index=False)
    df_competitor.to_csv("data/raw/competitor_pricing.csv", index=False)
    df_sales.to_csv("data/raw/historical_sales.csv", index=False)

    # ------------------------------
    # Check shapes
    # ------------------------------
    print("Dummy data generated successfully!")
    print("Product Catalog:", df_products.shape)
    print("Inventory:", df_inventory.shape)
    print("Customer Behavior:", df_customer.shape)
    print("Competitor Pricing:", df_competitor.shape)
    print("Historical Sales:", df_sales.shape)

    return df_products, df_inventory, df_customer, df_competitor, df_sales
