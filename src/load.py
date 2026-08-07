import time
import psycopg2

MAX_RETRIES = 5
WAIT_SECONDS = 2


def get_database_connection():
    """
    Connect to PostgreSQL with retry logic.
    """

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"Attempt {attempt}: Connecting to PostgreSQL...")

            connection = psycopg2.connect(
                host="postgres",
                port=5432,
                database="airflow",
                user="airflow",
                password="airflow"
            )

            print("Connected to PostgreSQL.")
            return connection

        except psycopg2.OperationalError as e:
            print(f"Connection failed: {e}")

            if attempt == MAX_RETRIES:
                print("Maximum retries reached.")
                raise

            print(f"Waiting {WAIT_SECONDS} seconds before retrying...\n")
            time.sleep(WAIT_SECONDS)


def load_data(transformed_data):
    """
    Create the weather table if it doesn't exist
    and insert one weather record.
    """

    connection = get_database_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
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
        """)

        cursor.execute("""
            ALTER TABLE weather
            ADD COLUMN IF NOT EXISTS collected_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
            ADD COLUMN IF NOT EXISTS wind_speed FLOAT,
            ADD COLUMN IF NOT EXISTS weather_code INT,
            ADD COLUMN IF NOT EXISTS weather_condition TEXT;
        """)

        cursor.execute("""
            INSERT INTO weather (
                temperature,
                humidity,
                latitude,
                longitude,
                wind_speed,
                weather_code,
                weather_condition
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s);
        """, (
            transformed_data["temperature"],
            transformed_data["humidity"],
            transformed_data["location"]["latitude"],
            transformed_data["location"]["longitude"],
            transformed_data["wind_speed"],
            transformed_data["weather_code"],
            transformed_data["weather_condition"]
        ))

        connection.commit()

        print("Weather data loaded successfully!")

    finally:
        cursor.close()
        connection.close()
        print("Database connection closed.")
