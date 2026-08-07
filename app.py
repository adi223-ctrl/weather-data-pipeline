import os

import pandas as pd
import psycopg2
import requests
import streamlit as st

from src.extract import extract_data, get_coordinates


DEFAULT_CITY = os.getenv("WEATHER_CITY", "Paris")
DB_CONFIG = {
    "host": os.getenv("WEATHER_DB_HOST", "localhost"),
    "port": int(os.getenv("WEATHER_DB_PORT", "5432")),
    "database": os.getenv("WEATHER_DB_NAME", "airflow"),
    "user": os.getenv("WEATHER_DB_USER", "airflow"),
    "password": os.getenv("WEATHER_DB_PASSWORD", "airflow"),
}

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


st.set_page_config(
    page_title="Weather Analytics Platform",
    page_icon="W",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
    :root {
        --app-bg: #f5f8fb;
        --surface: #ffffff;
        --surface-soft: #eef5f8;
        --ink: #13202a;
        --muted: #617080;
        --line: #d8e2ea;
        --sidebar-bg: #ffffff;
        --sidebar-ink: #13202a;
        --sidebar-muted: #5c6b78;
        --accent: #147f8f;
        --accent-strong: #0f6176;
        --accent-soft: rgba(20, 127, 143, 0.12);
        --hero-a: rgba(20, 127, 143, 0.12);
        --hero-b: rgba(47, 111, 237, 0.08);
        --shadow: rgba(19, 32, 42, 0.08);
        --condition-bg: #13202a;
        --condition-ink: #ffffff;
        --condition-muted: #d7e5ea;
    }
    @media (prefers-color-scheme: dark) {
        :root {
            --app-bg: #0d1117;
            --surface: #151b23;
            --surface-soft: #1d2631;
            --ink: #eef4f8;
            --muted: #a8b3bd;
            --line: #2b3642;
            --sidebar-bg: #101720;
            --sidebar-ink: #f4f8fb;
            --sidebar-muted: #a8b3bd;
            --accent: #43c6d6;
            --accent-strong: #79d9e4;
            --accent-soft: rgba(67, 198, 214, 0.16);
            --hero-a: rgba(67, 198, 214, 0.12);
            --hero-b: rgba(99, 155, 255, 0.10);
            --shadow: rgba(0, 0, 0, 0.30);
            --condition-bg: #1d2631;
            --condition-ink: #f4f8fb;
            --condition-muted: #bdc9d2;
        }
    }
    .stApp {
        background: var(--app-bg);
        color: var(--ink);
    }
    .block-container {
        padding-top: 2rem;
    }
    h1, h2, h3, p, label, span, div {
        letter-spacing: 0;
    }
    section[data-testid="stSidebar"] {
        background: var(--sidebar-bg);
        border-right: 1px solid var(--line);
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] span {
        color: var(--sidebar-ink);
    }
    div[data-testid="stMetric"] {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 8px;
        padding: 14px 16px;
        box-shadow: 0 8px 24px var(--shadow);
    }
    div[data-testid="stMetric"] label {
        color: var(--muted);
    }
    div[data-testid="stMetricValue"] {
        color: var(--ink);
        font-size: 1.7rem;
    }
    .hero {
        border: 1px solid var(--line);
        border-radius: 8px;
        padding: 22px 24px;
        margin-bottom: 18px;
        background:
            linear-gradient(135deg, var(--hero-a), var(--hero-b)),
            var(--surface);
        box-shadow: 0 14px 34px var(--shadow);
    }
    .hero h1 {
        margin: 0 0 8px 0;
        font-size: 2.2rem;
        letter-spacing: 0;
    }
    .hero p {
        margin: 0;
        color: var(--muted);
        font-size: 1rem;
    }
    .condition-card {
        background: var(--condition-bg);
        color: var(--condition-ink);
        border-radius: 8px;
        padding: 18px 20px;
        margin: 12px 0 18px 0;
        border-left: 6px solid var(--accent);
        box-shadow: 0 16px 34px var(--shadow);
    }
    .condition-card h2 {
        margin: 0 0 6px 0;
        font-size: 1.35rem;
        letter-spacing: 0;
    }
    .condition-card p {
        margin: 0;
        color: var(--condition-muted);
    }
    div[data-testid="stDataFrame"] {
        border: 1px solid var(--line);
        border-radius: 8px;
        overflow: hidden;
    }
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    div[data-baseweb="textarea"] > div {
        background: var(--surface);
        border-color: var(--line);
        color: var(--ink);
    }
    div[data-baseweb="select"] span,
    div[data-baseweb="input"] input {
        color: var(--ink);
    }
    div[data-testid="stRadio"] label p,
    div[data-testid="stSelectbox"] label p,
    div[data-testid="stTextInput"] label p,
    div[data-testid="stSlider"] label p,
    div[data-testid="stMultiSelect"] label p {
        color: var(--ink);
    }
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label p {
        color: var(--sidebar-ink);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def weather_condition(code):
    if pd.isna(code):
        return "Unknown"
    return WEATHER_CONDITIONS.get(int(code), f"Unknown condition ({int(code)})")


def condition_tone(condition):
    condition = condition.lower()
    if "thunderstorm" in condition or "heavy" in condition or "violent" in condition:
        return "High attention"
    if "rain" in condition or "drizzle" in condition or "snow" in condition:
        return "Wet weather"
    if "fog" in condition or "overcast" in condition:
        return "Low visibility"
    return "Comfortable"


def get_database_connection():
    return psycopg2.connect(**DB_CONFIG)


def ensure_weather_table(connection):
    with connection.cursor() as cursor:
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS weather (
                id SERIAL PRIMARY KEY,
                collected_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
                temperature FLOAT,
                humidity FLOAT,
                latitude FLOAT,
                longitude FLOAT,
                wind_speed FLOAT,
                weather_code INT,
                weather_condition TEXT
            );
            """
        )
        cursor.execute(
            """
            ALTER TABLE weather
            ADD COLUMN IF NOT EXISTS collected_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
            ADD COLUMN IF NOT EXISTS wind_speed FLOAT,
            ADD COLUMN IF NOT EXISTS weather_code INT,
            ADD COLUMN IF NOT EXISTS weather_condition TEXT;
            """
        )


@st.cache_data(ttl=60)
def load_history(limit=200):
    query = """
        SELECT
            id,
            collected_at,
            temperature,
            humidity,
            latitude,
            longitude,
            wind_speed,
            weather_code,
            weather_condition
        FROM weather
        ORDER BY id DESC
        LIMIT %s;
    """

    try:
        with get_database_connection() as connection:
            ensure_weather_table(connection)
            with connection.cursor() as cursor:
                cursor.execute(query, (limit,))
                rows = cursor.fetchall()
                columns = [column.name for column in cursor.description]
                return pd.DataFrame(rows, columns=columns)
    except Exception as exc:
        st.warning(f"Unable to load weather history: {exc}")
        return pd.DataFrame()


@st.cache_data(ttl=600)
def load_forecast(city, days):
    latitude, longitude = get_coordinates(city)
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": latitude,
            "longitude": longitude,
            "timezone": "auto",
            "forecast_days": days,
            "daily": ",".join(
                [
                    "temperature_2m_max",
                    "temperature_2m_min",
                    "precipitation_probability_max",
                    "wind_speed_10m_max",
                    "weather_code",
                ]
            ),
        },
        timeout=15,
    )
    response.raise_for_status()
    daily = response.json()["daily"]
    forecast = pd.DataFrame(daily)
    forecast["condition"] = forecast["weather_code"].apply(weather_condition)
    return forecast


def add_condition_columns(dataframe):
    if dataframe.empty:
        return dataframe

    dataframe = dataframe.copy()
    dataframe["condition"] = dataframe["weather_condition"]
    missing_condition = dataframe["condition"].isna() | (dataframe["condition"] == "")
    dataframe.loc[missing_condition, "condition"] = dataframe.loc[
        missing_condition, "weather_code"
    ].apply(weather_condition)
    dataframe["collected_at"] = pd.to_datetime(dataframe["collected_at"])
    dataframe["collected"] = dataframe["collected_at"].dt.strftime("%Y-%m-%d %H:%M")
    return dataframe


def render_hero(title, subtitle):
    st.markdown(
        f"""
        <div class="hero">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_condition_card(city, condition, temperature, humidity, wind_speed):
    tone = condition_tone(condition)
    st.markdown(
        f"""
        <div class="condition-card">
            <h2>{city.title()}: {condition}</h2>
            <p>{tone} - {temperature} C - {humidity}% humidity - {wind_speed} km/h wind</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_current_metrics(weather_info):
    current = weather_info["current"]
    condition = weather_condition(current["weather_code"])
    columns = st.columns(4)

    columns[0].metric("Temperature", f"{current['temperature_2m']} C")
    columns[1].metric("Humidity", f"{current['relative_humidity_2m']} %")
    columns[2].metric("Wind speed", f"{current['wind_speed_10m']} km/h")
    columns[3].metric("Condition", condition)
    return condition


def render_home():
    render_hero(
        "Weather Analytics Platform",
        "Live conditions, local observations, and readable forecast insights.",
    )

    default_cities = ["Paris", "London", "New York", "Tokyo", "Sydney"]
    selected_city = st.selectbox("Quick city", default_cities, index=0)
    custom_city = st.text_input("Or enter a city", value=selected_city)

    compare_enabled = st.toggle("Compare with another city")
    compare_city = None
    if compare_enabled:
        compare_city = st.text_input("Comparison city", value="London")

    if st.button("Check Weather", type="primary", width="stretch"):
        with st.spinner("Fetching current weather data..."):
            weather_info = extract_data(custom_city)

        current = weather_info["current"]
        condition = weather_condition(current["weather_code"])
        render_condition_card(
            custom_city,
            condition,
            current["temperature_2m"],
            current["relative_humidity_2m"],
            current["wind_speed_10m"],
        )
        render_current_metrics(weather_info)

        if compare_enabled and compare_city:
            with st.spinner("Fetching comparison city..."):
                compare_info = extract_data(compare_city)

            st.subheader("City comparison")
            compare_current = compare_info["current"]
            comparison = pd.DataFrame(
                [
                    {
                        "city": custom_city.title(),
                        "temperature": current["temperature_2m"],
                        "humidity": current["relative_humidity_2m"],
                        "wind_speed": current["wind_speed_10m"],
                        "condition": condition,
                    },
                    {
                        "city": compare_city.title(),
                        "temperature": compare_current["temperature_2m"],
                        "humidity": compare_current["relative_humidity_2m"],
                        "wind_speed": compare_current["wind_speed_10m"],
                        "condition": weather_condition(compare_current["weather_code"]),
                    },
                ]
            )
            st.dataframe(comparison, width="stretch", hide_index=True)
            st.bar_chart(
                comparison.set_index("city")[["temperature", "humidity", "wind_speed"]],
                width="stretch",
            )


def render_history():
    render_hero(
        "Weather History",
        "Stored pipeline records with readable weather conditions and interactive filters.",
    )

    limit = st.slider("Records to inspect", min_value=25, max_value=500, value=100, step=25)
    history = add_condition_columns(load_history(limit))

    if history.empty:
        st.info("No weather records are available yet.")
        return

    all_conditions = sorted(history["condition"].dropna().unique())
    selected_conditions = st.multiselect(
        "Conditions",
        options=all_conditions,
        default=all_conditions,
    )
    min_temp, max_temp = float(history["temperature"].min()), float(history["temperature"].max())
    selected_temp = st.slider(
        "Temperature range",
        min_value=min_temp,
        max_value=max_temp,
        value=(min_temp, max_temp),
    )

    filtered = history[
        history["condition"].isin(selected_conditions)
        & history["temperature"].between(selected_temp[0], selected_temp[1])
    ].sort_values("id")

    if filtered.empty:
        st.info("No records match the current filters.")
        return

    columns = st.columns(4)
    columns[0].metric("Visible records", len(filtered))
    columns[1].metric("Warmest", f"{filtered['temperature'].max():.1f} C")
    columns[2].metric("Most humid", f"{filtered['humidity'].max():.0f} %")
    columns[3].metric("Strongest wind", f"{filtered['wind_speed'].max():.1f} km/h")

    display_columns = [
        "id",
        "collected",
        "temperature",
        "humidity",
        "wind_speed",
        "condition",
        "latitude",
        "longitude",
    ]
    st.dataframe(
        filtered.sort_values("id", ascending=False)[display_columns],
        width="stretch",
        hide_index=True,
    )

    chart_data = filtered.set_index("id")[["temperature", "humidity", "wind_speed"]]
    st.line_chart(chart_data, width="stretch")

    map_data = filtered[["latitude", "longitude"]].dropna()
    if not map_data.empty:
        st.map(map_data, latitude="latitude", longitude="longitude", zoom=8)


def render_forecast():
    render_hero(
        "Weather Forecast",
        "Daily conditions translated from weather codes into human-readable outlooks.",
    )

    controls = st.columns([2, 1])
    city = controls[0].text_input("Forecast city", value=DEFAULT_CITY)
    days = controls[1].slider("Days", min_value=3, max_value=16, value=7)

    with st.spinner("Fetching forecast..."):
        forecast = load_forecast(city, days)

    forecast["time"] = pd.to_datetime(forecast["time"])
    forecast = forecast.rename(
        columns={
            "time": "date",
            "temperature_2m_max": "high_temperature",
            "temperature_2m_min": "low_temperature",
            "precipitation_probability_max": "rain_probability",
            "wind_speed_10m_max": "wind_speed",
        }
    )
    forecast["date_label"] = forecast["date"].dt.strftime("%a, %b %d")

    today = forecast.iloc[0]
    render_condition_card(
        city,
        today["condition"],
        today["high_temperature"],
        today["rain_probability"],
        today["wind_speed"],
    )

    columns = st.columns(4)
    columns[0].metric("Highest temp", f"{forecast['high_temperature'].max():.1f} C")
    columns[1].metric("Lowest temp", f"{forecast['low_temperature'].min():.1f} C")
    columns[2].metric("Peak rain chance", f"{forecast['rain_probability'].max():.0f} %")
    columns[3].metric("Peak wind", f"{forecast['wind_speed'].max():.1f} km/h")

    st.dataframe(
        forecast[
            [
                "date_label",
                "condition",
                "high_temperature",
                "low_temperature",
                "rain_probability",
                "wind_speed",
            ]
        ],
        width="stretch",
        hide_index=True,
    )

    forecast_indexed = forecast.set_index("date")
    st.line_chart(
        forecast_indexed[["high_temperature", "low_temperature"]],
        width="stretch",
    )

    detail_columns = st.columns(2)
    detail_columns[0].bar_chart(
        forecast_indexed["rain_probability"],
        width="stretch",
    )
    detail_columns[1].bar_chart(
        forecast_indexed["wind_speed"],
        width="stretch",
    )


def render_analytics():
    render_hero(
        "Analytics Dashboard",
        "Pipeline trends, condition frequency, and relationships across collected records.",
    )

    history = add_condition_columns(load_history(500))
    if history.empty:
        st.info("No records available for analytics yet.")
        return

    latest = history.sort_values("id", ascending=False).iloc[0]

    columns = st.columns(4)
    columns[0].metric("Records", len(history))
    columns[1].metric("Latest temperature", f"{latest['temperature']} C")
    columns[2].metric("Average humidity", f"{history['humidity'].mean():.1f} %")
    columns[3].metric("Latest condition", latest["condition"])

    tab_summary, tab_trends, tab_conditions = st.tabs(
        ["Summary", "Trends", "Conditions"]
    )

    with tab_summary:
        numeric_columns = ["temperature", "humidity", "wind_speed"]
        summary = history[numeric_columns].describe().round(2)
        st.dataframe(summary, width="stretch")

        scatter_data = history[["temperature", "humidity", "wind_speed"]].dropna()
        if len(scatter_data) > 1:
            st.scatter_chart(
                scatter_data,
                x="temperature",
                y="humidity",
                size="wind_speed",
                width="stretch",
            )
        else:
            st.info("More records are needed for relationship charts.")

    with tab_trends:
        sorted_history = history.sort_values("id")
        st.line_chart(
            sorted_history.set_index("id")[["temperature", "humidity", "wind_speed"]],
            width="stretch",
        )

    with tab_conditions:
        condition_counts = (
            history["condition"]
            .dropna()
            .value_counts()
            .rename_axis("condition")
            .reset_index(name="records")
        )
        st.dataframe(condition_counts, width="stretch", hide_index=True)
        st.bar_chart(
            condition_counts,
            x="condition",
            y="records",
            width="stretch",
        )


PAGES = {
    "Home": render_home,
    "History": render_history,
    "Forecast": render_forecast,
    "Analytics": render_analytics,
}


st.sidebar.title("Weather Console")
selected_page = st.sidebar.radio("Go to", list(PAGES.keys()))
PAGES[selected_page]()
