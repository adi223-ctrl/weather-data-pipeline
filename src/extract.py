import os

import requests


DEFAULT_CITY = os.getenv("WEATHER_CITY", "Paris")


def get_coordinates(city):
    """
    Get latitude and longitude from a city name.
    """

    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": city,
        "count": 1
    }

    response = requests.get(url, params=params)
    data = response.json()

    if "results" not in data:
        raise Exception(f"City '{city}' not found.")

    latitude = data["results"][0]["latitude"]
    longitude = data["results"][0]["longitude"]

    return latitude, longitude


def extract_data(city=None):
    """
    Fetch current weather data for the given city.
    """

    city = city or DEFAULT_CITY
    latitude, longitude = get_coordinates(city)

    api_url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={latitude}"
        f"&longitude={longitude}"
        f"&current="
        f"temperature_2m,"
        f"relative_humidity_2m,"
        f"wind_speed_10m,"
        f"weather_code"
    )

    response = requests.get(api_url)

    if response.status_code != 200:
        raise Exception(f"Failed to fetch weather data: {response.status_code}")

    return response.json()


if __name__ == "__main__":

    city = input("Enter city: ")

    weather_data = extract_data(city)

    print(weather_data)
