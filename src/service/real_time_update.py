# fashion_pricing/src/service/real_time_update.py

import pandas as pd
import numpy as np
import time
import random
import os

def simulate_real_time_update(df, num_iterations=5, update_interval=5):
    """
    Simulate real-time dynamic pricing updates.
    
    Parameters:
    - df : pandas.DataFrame
        DataFrame returned by pricing_engine.run() containing base prices and factors.
    - num_iterations : int
        Number of simulation iterations.
    - update_interval : int
        Time interval (in seconds) between iterations (simulate real-time).
    """

    # Ensure processed folder exists
    os.makedirs("data/processed", exist_ok=True)

    for i in range(num_iterations):
        # ------------------------------
        # Simulate changes in stock & demand
        # ------------------------------
        df['current_stock'] = df['current_stock'].apply(lambda x: max(0, x + random.randint(-5,5)))
        df['purchases'] = df['purchases'].apply(lambda x: max(0, x + random.randint(-3,3)))

        # ------------------------------
        # Recalculate recommended price using Step 3 logic
        # ------------------------------

        # Stock factor
        target_stock = 100
        df['stock_factor'] = (target_stock - df['current_stock']) / target_stock
        df['stock_factor'] = df['stock_factor'].clip(-0.5, 0.5)

        # Demand factor
        df['demand_ratio'] = df['purchases'] / (df['add_to_cart'] + 1)
        df['demand_factor'] = (df['demand_ratio'] - df['demand_ratio'].mean()) / df['demand_ratio'].std()
        df['demand_factor'] = df['demand_factor'].clip(-0.5, 0.5)

        # Competitor factor
        df['competitor_factor'] = (df['competitor_price'] - df['base_price']) / df['base_price']
        df['competitor_factor'] = df['competitor_factor'].clip(-0.3, 0.3)

        # Weighted adjustment
        w_stock = 0.4
        w_demand = 0.4
        w_comp = 0.2
        df['adjustment_pct'] = w_stock*df['stock_factor'] + w_demand*df['demand_factor'] + w_comp*df['competitor_factor']
        df['adjustment_pct'] = df['adjustment_pct'].clip(-0.10, 0.10)

        # Compute recommended price
        df['recommended_price'] = df['base_price'] * (1 + df['adjustment_pct'])
        min_margin = 0.2
        df['recommended_price'] = np.maximum(df['recommended_price'], df['cost_price']*(1 + min_margin))
        df['recommended_price'] = (np.round(df['recommended_price']/10)*10) - 1  # e.g., 799, 1299

        # ------------------------------
        # Preview top 5 price changes
        # ------------------------------
        df['price_change'] = df['recommended_price'] - df['base_price']
        top_changes = df.sort_values('price_change', key=abs, ascending=False).head(5)
        print(f"\n--- Update {i+1} ---")
        print(top_changes[['product_id','base_price','recommended_price','price_change']])

        # ------------------------------
        # Save updated prices
        # ------------------------------
        df[['product_id','base_price','recommended_price']].to_csv(
            "data/processed/recommended_prices.csv", index=False
        )

        # Simulate real-time delay
        time.sleep(update_interval)

    print("Real-time price simulation completed!")
    return df
