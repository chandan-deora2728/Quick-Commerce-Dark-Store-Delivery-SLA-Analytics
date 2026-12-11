import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
SQL_PATH = BASE_DIR / "sql" / "qcommerce_kpi_queries.sql"
CHARTS_DIR = BASE_DIR / "outputs" / "charts"
PBI_DIR = BASE_DIR / "outputs" / "powerbi_ready"
DB_PATH = DATA_DIR / "qcommerce.db"

CHARTS_DIR.mkdir(parents=True, exist_ok=True)
PBI_DIR.mkdir(parents=True, exist_ok=True)
sns.set_theme(style="whitegrid")


def main():
    conn = sqlite3.connect(DB_PATH)
    for tbl in ["dark_stores", "orders"]:
        pd.read_csv(DATA_DIR / f"{tbl}.csv").to_sql(tbl, conn, if_exists="replace", index=False)

    raw_sql = SQL_PATH.read_text(encoding="utf-8")
    queries = [s.strip() for s in raw_sql.split(";") if "SELECT" in s.upper()]
    names = ["store_sla_ranking", "hourly_sla_breach", "cancellation_revenue_leakage"]

    dfs = {}
    for name, q in zip(names, queries):
        df = pd.read_sql_query(q, conn)
        df.to_csv(PBI_DIR / f"{name}.csv", index=False)
        dfs[name] = df
        print(f"Exported {name}.csv ({len(df)} rows)")

    # Chart 1: Dark Store SLA Compliance (%)
    sdf = dfs["store_sla_ranking"].sort_values("sla_compliance_pct", ascending=True)
    fig, ax = plt.subplots(figsize=(9, 5))
    colors = ["#d9534f" if v < 65 else "#2e8b57" for v in sdf["sla_compliance_pct"]]
    ax.barh(sdf["store_name"], sdf["sla_compliance_pct"], color=colors)
    for i, v in enumerate(sdf["sla_compliance_pct"]):
        ax.text(v + 0.8, i, f"{v:.1f}%", va="center", fontweight="bold")
    ax.set_xlim(0, 100)
    ax.set_title("15-Min Delivery SLA Compliance (%) by Dark Store", fontsize=13, fontweight="bold")
    ax.set_xlabel("SLA Compliance (%)")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "01_store_sla_compliance.png", dpi=150)
    plt.close()

    # Chart 2: Hourly Delivery Time & SLA Breach Rate
    hdf = dfs["hourly_sla_breach"]
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.plot(hdf["order_hour"], hdf["sla_breach_pct"], marker="o", linewidth=2.5, color="#c0392b")
    ax.axvspan(18, 21, color="#f9e79f", alpha=0.45, label="Evening Peak (6-9 PM)")
    ax.set_title("Hourly SLA Breach Rate (%) Across Dark Stores", fontsize=13, fontweight="bold")
    ax.set_xlabel("Hour of Day (24h)")
    ax.set_ylabel("SLA Breach Rate (%)")
    ax.legend()
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "02_hourly_sla_breach.png", dpi=150)
    plt.close()

    # Chart 3: Lost GMV by Cancellation Reason
    cdf = dfs["cancellation_revenue_leakage"]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    sns.barplot(data=cdf, x="cancel_reason", y="lost_revenue_inr", color="#3b5998", ax=ax)
    for i, row in cdf.iterrows():
        ax.text(i, row["lost_revenue_inr"] + 1500, f"INR {row['lost_revenue_inr']:,.0f}", ha="center", fontweight="bold")
    ax.set_title("Revenue Leakage (INR) by Cancellation Reason", fontsize=13, fontweight="bold")
    ax.set_xlabel("Cancellation Reason")
    ax.set_ylabel("Lost GMV (INR)")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "03_cancellation_revenue_leakage.png", dpi=150)
    plt.close()

    conn.close()
    print("\n--- Summary KPIs ---")
    print("Total Delivered GMV (INR):", round(sdf["delivered_gmv_inr"].sum(), 2))
    print("Total Lost GMV (INR):", round(sdf["lost_gmv_inr"].sum(), 2))
    print("Top SLA Store:", sdf.iloc[-1]["store_name"], f"{sdf.iloc[-1]['sla_compliance_pct']}%")
    print("Lowest SLA Store:", sdf.iloc[0]["store_name"], f"{sdf.iloc[0]['sla_compliance_pct']}%")
    print(cdf.to_string(index=False))

if __name__ == "__main__":
    main()
