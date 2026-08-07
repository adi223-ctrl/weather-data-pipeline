WEATHER_CONDITIONS = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def weather_condition(code):
    return WEATHER_CONDITIONS.get(int(code), f"Unknown condition ({int(code)})")


def transform_data(weather_data):
    weather_code = weather_data["current"]["weather_code"]
    transformed_data = {
        "temperature": weather_data["current"]["temperature_2m"],
        "humidity": weather_data["current"]["relative_humidity_2m"],
        "location": {
            "latitude": weather_data["latitude"],
            "longitude": weather_data["longitude"]
        },
        "wind_speed": weather_data["current"]["wind_speed_10m"],
        "weather_code": weather_code,
        "weather_condition": weather_condition(weather_code)
    }
    return transformed_data             
