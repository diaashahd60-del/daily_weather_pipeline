import json
import os
from datetime import datetime
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

CITIES = [
    {"name": "Cairo", "latitude": 30.0444, "longitude": 31.2357},
    {"name": "Berlin", "latitude": 52.5200, "longitude": 13.4050},
    {"name": "Tokyo", "latitude": 35.6762, "longitude": 139.6503},
]

API_URL = "https://api.open-meteo.com/v1/forecast"
DAILY_VARIABLES = ["temperature_2m_max", "temperature_2m_min", "rain_sum"]
REQUIRED_FIELDS = ["time", "temperature_2m_max", "temperature_2m_min", "rain_sum"]
BRONZE_FOLDER = "data/bronze"

retry_rules = Retry(
    total=3,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
)
session = requests.Session()
session.mount("https://", HTTPAdapter(max_retries=retry_rules))


def fetch_city_weather(city):
    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "daily": ",".join(DAILY_VARIABLES),
        "timezone": "auto",
    }

    response = session.get(API_URL, params=params, timeout=30)
    response.raise_for_status()
    data = response.json()

    if "daily" not in data:
        raise ValueError("Daily weather data is missing")

    for field in REQUIRED_FIELDS:
        if field not in data["daily"]:
            raise ValueError(f"Missing field: {field}")

    daily = data["daily"]
    lengths = [len(daily[field]) for field in REQUIRED_FIELDS]
    if len(set(lengths)) != 1:
        raise ValueError("Daily data arrays have different lengths")

    return data


def save_to_bronze(city_name, raw_data, run_date, run_time):
    day_folder = os.path.join(BRONZE_FOLDER, run_date)
    os.makedirs(day_folder, exist_ok=True)

    file_name = f"{city_name.lower()}_{run_date}_{run_time}.json"
    file_path = os.path.join(day_folder, file_name)

    bronze_record = {
        "source": "open-meteo",
        "city": city_name,
        "fetched_at": f"{run_date} {run_time}",
        "raw_response": raw_data,
    }

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(bronze_record, f, indent=2, ensure_ascii=False)

    return file_path


def main():
    now = datetime.now()
    run_date = now.strftime("%Y-%m-%d")
    run_time = now.strftime("%H-%M-%S")

    print(f"Starting Bronze ingestion at {run_date} {run_time}")

    for city in CITIES:
        print(f" -> Fetching {city['name']} ...")
        raw_data = fetch_city_weather(city)
        file_path = save_to_bronze(city["name"], raw_data, run_date, run_time)
        print(f"    saved to: {file_path}")

    print("Done. Raw files are in the bronze folder.")


if __name__ == "__main__":
    main()