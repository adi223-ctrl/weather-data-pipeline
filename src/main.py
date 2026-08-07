from extract import extract_data
from transform import transform_data
from load import load_data

def main():
    # Extract data from the API
    weather_data = extract_data()
    
    # Transform the extracted data
    transformed_data = transform_data(weather_data)

    
    # Load data into postgresql database
    load_data(transformed_data)

if __name__ == "__main__":
    main()
    