# fashion_pricing/src/service/pricing_engine.py

import pandas as pd
import numpy as np
import os

def apply_pricing_rules():
    # ------------------------------
    # Create processed folder if not exists
    # ------------------------------
    os.makedirs("data/processed", exist_ok=True)

    # ------------------------------
    # 1️⃣ Load CSVs
    # ------------------------------
    df_products = pd.read_csv("data/raw/product_catalog.csv")
    df_inventory = pd.read_csv("data/raw/inventory.csv")
    df_customer = pd.read_csv("data/raw/customer_behavior.csv")
    df_competitor = pd.read_csv("data/raw/competitor_pricing.csv")
    df_sales = pd.read_csv("data/raw/historical_sales.csv")  # optional for now

    # ------------------------------
    # 2️⃣ Merge datasets
    # ------------------------------
    df = df_products.merge(df_inventory, on="product_id", how="left")
    df = df.merge(df_customer, on="product_id", how="left")
    df = df.merge(
        df_competitor.groupby("product_id")["competitor_price"].mean().reset_index(),
        on="product_id",
        how="left",
        suffixes=('', '_comp')
    )

    # Fill missing competitor price with base price
    df['competitor_price'].fillna(df['base_price'], inplace=True)

    # ------------------------------
    # 3️⃣ Compute Factors
    # ------------------------------

    # 3a. Stock factor
    target_stock = 100
    df['stock_factor'] = (target_stock - df['current_stock']) / target_stock
    df['stock_factor'] = df['stock_factor'].clip(-0.5, 0.5)

    # 3b. Demand factor
    df['demand_ratio'] = df['purchases'] / (df['add_to_cart'] + 1)
    df['demand_factor'] = (df['demand_ratio'] - df['demand_ratio'].mean()) / df['demand_ratio'].std()
    df['demand_factor'] = df['demand_factor'].clip(-0.5, 0.5)

    # 3c. Competitor factor
    df['competitor_factor'] = (df['competitor_price'] - df['base_price']) / df['base_price']
    df['competitor_factor'] = df['competitor_factor'].clip(-0.3, 0.3)

    # ------------------------------
    # 4️⃣ Weighted Adjustment
    # ------------------------------
    w_stock = 0.4
    w_demand = 0.4
    w_comp = 0.2

    df['adjustment_pct'] = w_stock*df['stock_factor'] + w_demand*df['demand_factor'] + w_comp*df['competitor_factor']
    df['adjustment_pct'] = df['adjustment_pct'].clip(-0.10, 0.10)

    # ------------------------------
    # 5️⃣ Compute Recommended Price
    # ------------------------------
    df['recommended_price'] = df['base_price'] * (1 + df['adjustment_pct'])
    min_margin = 0.2
    df['recommended_price'] = np.maximum(df['recommended_price'], df['cost_price'] * (1 + min_margin))
    df['recommended_price'] = np.minimum(df['recommended_price'], df['base_price'] * 1.2)

    # Round price to nearest 9 for e-commerce feel
    df['recommended_price'] = (np.round(df['recommended_price'] / 10) * 10) - 1

    # ------------------------------
    # 6️⃣ Preview & Save
    # ------------------------------
    print("Top 5 recommended prices:")
    print(df[['product_id','base_price','recommended_price','stock_factor','demand_factor','competitor_factor']].head())

    df[['product_id','base_price','recommended_price']].to_csv("data/processed/recommended_prices.csv", index=False)
    
    # Return DataFrame for next step
    return df
