# Weather Data Pipeline

A weather analytics project that combines an Apache Airflow ETL pipeline, PostgreSQL storage, Open-Meteo weather data, and an interactive Streamlit dashboard.

## Features

- Hourly Airflow DAG with `extract`, `transform`, and `load` tasks
- Weather extraction from Open-Meteo by city name
- PostgreSQL loading with automatic table creation and lightweight schema updates
- Streamlit dashboard for:
  - Current weather lookup
  - City-to-city comparison
  - Weather history from Postgres
  - 3-16 day forecast view
  - Analytics tabs for summary, trends, and weather condition frequency
- Human-readable weather conditions instead of raw weather codes
- Light and dark mode compatible dashboard styling

## Tech Stack

- Python 3.12
- Apache Airflow 2.10.5
- PostgreSQL
- Redis
- Docker Compose
- Streamlit
- Pandas
- Open-Meteo API

## Project Structure

```text
weather-data-pipeline/
+-- dags/
|   +-- weather_pipeline.py
+-- src/
|   +-- extract.py
|   +-- transform.py
|   +-- load.py
|   +-- main.py
+-- app.py
+-- docker-compose.yml
+-- Dockerfile
+-- requirements.txt
+-- README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/adi223-ctrl/weather-data-pipeline.git
cd weather-data-pipeline
```

### 2. Create a virtual environment

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Start Airflow and PostgreSQL

```bash
docker compose up -d
```

Airflow UI:

```text
http://localhost:8080
```

Default Airflow login:

```text
Username: admin
Password: admin
```

### 4. Run the Streamlit dashboard

```bash
streamlit run app.py
```

Streamlit UI:

```text
http://localhost:8501
```

## Configuration

The project uses these optional environment variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `WEATHER_CITY` | `Paris` | Default city for the Airflow DAG and app |
| `WEATHER_DB_HOST` | `localhost` | Streamlit database host |
| `WEATHER_DB_PORT` | `5432` | Streamlit database port |
| `WEATHER_DB_NAME` | `airflow` | PostgreSQL database name |
| `WEATHER_DB_USER` | `airflow` | PostgreSQL username |
| `WEATHER_DB_PASSWORD` | `airflow` | PostgreSQL password |

Inside Airflow containers, the database host is `postgres`, which is already configured in `src/load.py`.

## Airflow DAG

The DAG is defined in `dags/weather_pipeline.py`.

Pipeline flow:

```text
extract -> transform -> load
```

- `extract`: fetches weather data for the configured city
- `transform`: keeps useful values and converts raw weather codes into readable conditions
- `load`: creates or updates the `weather` table and inserts the latest weather record

## Database Table

The pipeline stores records in the `weather` table:

| Column | Description |
| --- | --- |
| `id` | Auto-generated record ID |
| `collected_at` | Insert timestamp |
| `temperature` | Current temperature |
| `humidity` | Relative humidity |
| `latitude` | City latitude |
| `longitude` | City longitude |
| `wind_speed` | Current wind speed |
| `weather_code` | Original Open-Meteo weather code |
| `weather_condition` | Human-readable weather condition |

## Useful Commands

Check DAG import errors:

```bash
docker exec weather-airflow-scheduler airflow dags list-import-errors
```

Test the DAG:

```bash
docker exec weather-airflow-worker airflow dags test weather_pipeline 2026-08-06T21:00:00+00:00
```

Inspect stored weather records:

```bash
docker exec weather-airflow-postgres psql -U airflow -d airflow -c "SELECT * FROM weather ORDER BY id DESC LIMIT 5;"
```

## Notes

- Generated logs are ignored by git.
- The dashboard reads from the local Postgres container by default.
- New records store readable weather conditions, while older records may show `Unknown` if they were created before condition support was added.
