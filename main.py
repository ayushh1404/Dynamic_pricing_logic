# main.py
import os
import sys

# --- Ensure project root is always in sys.path ---
PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

# --- Import modular functions ---
from src.data.dummy_data import generate_dummy_data
from src.service.dynamic_pricing import apply_pricing_rules
from src.service.real_time_update import simulate_real_time_update


def main():
    print("=== Fashion Dynamic Pricing Pipeline ===\n")

    # -------------------------------
    # Step 1: Generate Dummy Data
    # -------------------------------
    print("[Step 1] Generating dummy product data...")
    product_catalog, inventory, customer_behavior, competitor_pricing, historical_sales = generate_dummy_data(num_products=10000)
    
    print("Dummy data generated successfully!")
    print("Product Catalog:", product_catalog.shape)
    print("Inventory:", inventory.shape)
    print("Customer Behavior:", customer_behavior.shape)
    print("Competitor Pricing:", competitor_pricing.shape)
    print("Historical Sales:", historical_sales.shape)

    # Save raw datasets
    os.makedirs(os.path.join(PROJECT_ROOT, "outputs"), exist_ok=True)
    product_catalog.to_csv("outputs/product_catalog.csv", index=False)
    inventory.to_csv("outputs/inventory.csv", index=False)
    customer_behavior.to_csv("outputs/customer_behavior.csv", index=False)
    competitor_pricing.to_csv("outputs/competitor_pricing.csv", index=False)
    historical_sales.to_csv("outputs/historical_sales.csv", index=False)
    print("✅ Saved all raw datasets to outputs/ folder.\n")

    # -------------------------------
    # Step 2: Apply Pricing Engine
    # -------------------------------
    print("[Step 2] Applying pricing engine to compute recommended prices...")
    # Merge datasets first inside the pricing engine if required
    master_df = apply_pricing_rules()
    master_df.to_csv("outputs/priced_products.csv", index=False)
    print("✅ Pricing engine applied. Saved to outputs/priced_products.csv\n")

    # -------------------------------
    # Step 3: Real-Time Updates
    # -------------------------------
    print("[Step 3] Simulating real-time updates...")
    updated_df = simulate_real_time_update(master_df)
    updated_df.to_csv("outputs/real_time_updated_products.csv", index=False)
    print("✅ Real-time updates applied. Saved to outputs/real_time_updated_products.csv\n")

    print("=== Pipeline Completed Successfully ===")


if __name__ == "__main__":
    main()
