import glob
import json
import os
import pandas as pd

BRONZE_FOLDER = "data/bronze"
SILVER_FOLDER = "data/silver"


def load_bronze_files():
    """Read every JSON file in the bronze folder and return one list of rows."""
    rows = []
    json_files = glob.glob(os.path.join(BRONZE_FOLDER, "**", "*.json"), recursive=True)
    print(f"Found {len(json_files)} bronze file(s)")

    for file_path in json_files:
        with open(file_path, "r", encoding="utf-8") as f:
            record = json.load(f)

        city = record["city"]
        fetched_at = record["fetched_at"]
        daily = record["raw_response"]["daily"]

        for date, t_max, t_min, rain in zip(
            daily["time"],
            daily["temperature_2m_max"],
            daily["temperature_2m_min"],
            daily["rain_sum"],
        ):
            rows.append({
                "city": city,
                "date": date,
                "temp_max_c": t_max,
                "temp_min_c": t_min,
                "rain_sum_mm": rain,
                "fetched_at": fetched_at,
            })

    return rows


def clean_dataframe(rows):
    """Build a DataFrame, fix data types and drop duplicates."""
    df = pd.DataFrame(rows)

    df["date"] = pd.to_datetime(df["date"])
    df["temp_max_c"] = df["temp_max_c"].astype(float)
    df["temp_min_c"] = df["temp_min_c"].astype(float)
    df["rain_sum_mm"] = df["rain_sum_mm"].astype(float)

    df = df.drop_duplicates(subset=["city", "date"], keep="last")
    df = df.sort_values(["city", "date"]).reset_index(drop=True)

    return df


def save_to_silver(df):
    """Write the clean DataFrame as partitioned Parquet files."""
    output_folder = os.path.join(SILVER_FOLDER, "weather")
    df.to_parquet(
        output_folder,
        engine="pyarrow",
        partition_cols=["city"],
        index=False,
    )
    return output_folder


def main():
    print("Starting Silver transformation")
    rows = load_bronze_files()
    df = clean_dataframe(rows)
    output_folder = save_to_silver(df)

    print(f"Saved {len(df)} clean rows to: {output_folder}")
    print()
    print("Preview of the clean data:")
    print(df.head(10).to_string(index=False))


if __name__ == "__main__":
    main()