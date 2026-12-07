# Daily Weather Pipeline — Medallion Architecture & Power BI Dashboard

An end-to-end weather data engineering and analytics project implementing the **Medallion Architecture** (`Bronze -> Silver -> Gold`) across **Cairo**, **Berlin**, and **Tokyo**. The pipeline combines Python scripts (`bronze_ingest.py`, `silver_transform.py`, `gold_transform.py`), **dbt** models and data quality tests on **DuckDB** (`dev.duckdb`), and an interactive **Power BI** Gold-layer dashboard (`pipeline weather_dashboard.pbix`).

## Architecture Overview
- **Bronze Layer (`scripts/bronze_ingest.py`):** Ingests raw daily weather forecast data into the project data layer.
- **Silver Layer (`scripts/silver_transform.py`):** Cleans and standardizes raw weather data into structured records.
- **Gold Layer (`scripts/gold_transform.py` & `weather_gold/`):** Builds analytics-ready daily and city-level summary datasets (`daily_weather_summary` and `city_weather_stats`) stored in `dev.duckdb` using `dbt` models and schema tests.
- **Visualization Layer (`Power BI`):** Delivers an interactive report over the Gold layer with KPI cards, temperature and rainfall visuals, and city filtering.

## dbt Models & Data Quality Tests
- **Models (`weather_gold/models/example/`):** Transforms weather records into business-ready daily and weekly city metrics, including maximum temperature (`Max of temp_max_c`), day classification (`day_type`: `'Rainy'` or `'Dry'`), hottest day, coldest night, total rainfall, and rainy days count.
- **Schema & Tests (`schema.yml`):** Enforces `not_null`, `unique`, and `accepted_values` tests (`['Rainy', 'Dry']`) across key columns and models.

## Power BI Dashboard
The Gold-layer report (`pipeline weather_dashboard.pbix`) includes:
- **Interactive City Filter:** Filter views dynamically across `Cairo`, `Berlin`, and `Tokyo`.
- **KPI Summary Cards:** Display key temperature extremes, total rainfall, and rainy days.
- **Analytical Visuals:** Line chart tracking temperature over time and column chart with data labels showing rainfall totals.

![Power BI Dashboard Preview](assets/dashboard_single_city.png)

## Design Decisions & Future Improvements
- **Why Airflow and Azure are not running live in this setup:** Because this project processes daily weather data for a focused set of cities locally using Python, DuckDB, `dbt`, and Power BI Desktop, omitting a live Airflow scheduler or always-on Azure cloud services keeps execution lightweight, fast, and cost-free.
- **Future Scalability:** A reference Airflow DAG design (`bronze_ingest >> silver_transform >> dbt_run >> dbt_test`) is documented for future scheduled daily automation and cloud/Data Lake scaling on Azure when needed.

## Repository Structure
```text
├── assets/
│   └── dashboard_single_city.png
├── data/
├── scripts/
│   ├── bronze_ingest.py
│   ├── silver_transform.py
│   └── gold_transform.py
├── weather_dbt/
├── weather_gold/
│   ├── models/
│   │   └── example/
│   │       └── gold_daily_weather.sql
│   ├── dbt_project.yml
│   └── dev.duckdb
├── pipeline weather_dashboard.pbix
└── README.md