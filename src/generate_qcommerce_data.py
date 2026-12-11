import numpy as np
import pandas as pd
from pathlib import Path

def generate_data(n_orders: int = 6000, seed: int = 2026):
    rng = np.random.default_rng(seed)

    dark_stores = pd.DataFrame({
        "store_id": [f"DS-{i:02d}" for i in range(1, 9)],
        "store_name": [
            "Jaipur Malviya Nagar", "Jaipur Vaishali", "Delhi Saket", "Gurugram DLF Ph-3",
            "Mumbai Powai", "Mumbai Lower Parel", "Bengaluru Koramangala", "Bengaluru HSR"
        ],
        "city": ["Jaipur", "Jaipur", "Delhi NCR", "Delhi NCR", "Mumbai", "Mumbai", "Bengaluru", "Bengaluru"],
        "zone_capacity_orders_hr": [45, 40, 65, 60, 70, 65, 75, 60]
    })

    store_ids = rng.choice(dark_stores["store_id"], size=n_orders, p=[0.11, 0.10, 0.14, 0.13, 0.14, 0.13, 0.14, 0.11])
    categories = rng.choice(["Fresh Produce", "Dairy & Bakery", "Snacks & Beverages", "Personal Care", "Instant Meals"],
                            size=n_orders, p=[0.28, 0.25, 0.24, 0.11, 0.12])
    hours = rng.choice(np.arange(7, 24), size=n_orders)
    is_peak = np.isin(hours, [8, 9, 10, 18, 19, 20, 21]).astype(int)
    weather = rng.choice(["Clear", "Rainy", "High Traffic"], size=n_orders, p=[0.72, 0.12, 0.16])

    # Picking + Delivery time (minutes)
    base_pick = rng.gamma(2.0, 1.8, size=n_orders)
    store_penalty = np.where(np.isin(store_ids, ["DS-05", "DS-07"]), 2.8, 0.0)
    peak_penalty = is_peak * rng.uniform(2.0, 5.5, size=n_orders)
    weather_penalty = np.where(weather == "Rainy", 5.0, np.where(weather == "High Traffic", 3.5, 0.0))
    travel_mins = rng.gamma(2.5, 2.8, size=n_orders) + store_penalty + peak_penalty + weather_penalty

    total_delivery_mins = np.clip(base_pick + travel_mins, 4.0, 48.0).round(1)
    promised_sla_mins = 15.0
    sla_breached = (total_delivery_mins > promised_sla_mins).astype(int)

    order_value_inr = np.clip(rng.lognormal(6.05, 0.55, size=n_orders), 99, 3500).round(2)
    items_count = rng.integers(1, 14, size=n_orders)

    # Order status & cancellation reasons
    cancel_prob = np.where(sla_breached == 1, 0.11, 0.025)
    is_cancelled = rng.random(n_orders) < cancel_prob
    order_status = np.where(is_cancelled, "Cancelled", "Delivered")
    cancel_reason = np.where(
        ~is_cancelled, "None",
        rng.choice(["Delivery Delay", "Item Stockout", "Customer Cancelled", "Rider Unavailable"],
                   size=n_orders, p=[0.46, 0.26, 0.16, 0.12])
    )

    dates = pd.date_range("2025-10-01", "2025-12-31", freq="D")
    order_dates = pd.to_datetime(rng.choice(dates, size=n_orders)).strftime("%Y-%m-%d")

    orders = pd.DataFrame({
        "order_id": [f"QC-{300000 + i}" for i in range(n_orders)],
        "order_date": order_dates,
        "order_hour": hours,
        "is_peak_hour": is_peak,
        "store_id": store_ids,
        "category": categories,
        "weather_condition": weather,
        "items_count": items_count,
        "order_value_inr": order_value_inr,
        "picking_time_mins": base_pick.round(1),
        "total_delivery_mins": total_delivery_mins,
        "promised_sla_mins": promised_sla_mins,
        "sla_breached": sla_breached,
        "order_status": order_status,
        "cancel_reason": cancel_reason,
    })

    return dark_stores, orders

if __name__ == "__main__":
    data_dir = Path(__file__).resolve().parents[1] / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    ds, orders = generate_data()
    ds.to_csv(data_dir / "dark_stores.csv", index=False)
    orders.to_csv(data_dir / "orders.csv", index=False)
    print(f"Generated {len(ds)} dark stores and {len(orders)} orders.")
