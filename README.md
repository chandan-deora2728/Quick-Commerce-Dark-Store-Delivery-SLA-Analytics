# Quick-Commerce Dark-Store & Delivery SLA Analytics

An end-to-end **SQL + Python** operations analytics project evaluating 15-minute delivery SLA compliance, peak-hour bottlenecks, rider efficiency, and revenue leakage across urban dark stores.

## Business Problem
Quick-commerce platforms promise ultra-fast (15-minute) deliveries. Late deliveries and stockout cancellations directly erode customer retention and unit economics. This project analyzes order-level telemetry to pinpoint which dark stores, time slots, and operational bottlenecks drive SLA breaches and revenue loss.

## Tech Stack
- **SQL (SQLite / PostgreSQL compatible):** CTEs, Window Functions (`DENSE_RANK()`, `ROUND()`, Conditional Aggregation), Subqueries
- **Python:** Pandas, NumPy, SQLite3, Matplotlib, Seaborn
- **BI Readiness:** Exports clean aggregated CSVs (`outputs/powerbi_ready/`) for Power BI / Tableau dashboards

## Project Structure
```text
quick-commerce-delivery-sla-analytics/
├── data/
│   ├── dark_stores.csv                 # 8 urban dark-store hubs
│   ├── orders.csv                      # 6,000 quick-commerce orders
│   └── qcommerce.db                    # Auto-generated SQLite database
├── sql/
│   └── qcommerce_kpi_queries.sql       # Production SQL KPI & SLA queries
├── src/
│   ├── generate_qcommerce_data.py      # Reproducible dataset generator
│   └── run_delivery_analytics.py       # SQL execution, KPI export & EDA charts
├── outputs/
│   ├── charts/                         # Saved SLA & bottleneck visualizations
│   └── powerbi_ready/                  # Aggregated summary CSVs for Power BI
├── requirements.txt
└── README.md
```

## How to Run
```bash
pip install -r requirements.txt
python src/run_delivery_analytics.py
```

## Author
**Chandan Deora** | [LinkedIn](https://www.linkedin.com/in/chandan3603241) | [GitHub](https://github.com/chandan-deora2728)
