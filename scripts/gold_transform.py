import os
import duckdb

SILVER_FOLDER = "data/silver/weather"
GOLD_FOLDER = "data/gold"


def main():
    os.makedirs(GOLD_FOLDER, exist_ok=True)
    silver_path = os.path.join(SILVER_FOLDER, "**", "*.parquet")

    daily_summary = duckdb.sql(f"""
        SELECT
            city,
            CAST(date AS DATE) AS weather_date,
            temp_max_c,
            temp_min_c,
            ROUND((temp_max_c + temp_min_c) / 2.0, 1) AS temp_avg_c,
            rain_sum_mm,
            CASE WHEN rain_sum_mm > 0 THEN 'Rainy' ELSE 'Dry' END AS day_type
        FROM read_parquet('{silver_path}', hive_partitioning = true)
        ORDER BY city, weather_date
    """).df()

    city_stats = duckdb.sql(f"""
        SELECT
            city,
            COUNT(*) AS days_count,
            ROUND(AVG(temp_max_c), 1) AS avg_max_c,
            ROUND(AVG(temp_min_c), 1) AS avg_min_c,
            ROUND(MAX(temp_max_c), 1) AS hottest_day_c,
            ROUND(MIN(temp_min_c), 1) AS coldest_night_c,
            ROUND(SUM(rain_sum_mm), 1) AS total_rain_mm,
            SUM(CASE WHEN rain_sum_mm > 0 THEN 1 ELSE 0 END) AS rainy_days
        FROM read_parquet('{silver_path}', hive_partitioning = true)
        GROUP BY city
        ORDER BY city
    """).df()

    daily_summary.to_parquet(os.path.join(GOLD_FOLDER, "daily_weather_summary.parquet"), index=False)
    daily_summary.to_csv(os.path.join(GOLD_FOLDER, "daily_weather_summary.csv"), index=False)

    city_stats.to_parquet(os.path.join(GOLD_FOLDER, "city_weather_stats.parquet"), index=False)
    city_stats.to_csv(os.path.join(GOLD_FOLDER, "city_weather_stats.csv"), index=False)

    print("Gold layer built. Two tables saved in data/gold/")
    print()
    print("daily_weather_summary (first rows):")
    print(daily_summary.head(10).to_string(index=False))
    print()
    print("city_weather_stats:")
    print(city_stats.to_string(index=False))


if __name__ == "__main__":
    main()