import pandas as pd
import numpy as np


def run_livestock_etl():
    print("Starting AgTech ETL Pipeline...")

    # 1. EXTRACTION
    raw_df = pd.read_csv("raw_iot_collars.csv")
    print(f"loaded {len(raw_df)} raw records.")

    # 2. TRANSFORMATION
    # Drop rows where the unique ID is missing
    cleaned_df = raw_df.dropna(subset=['animal_id']).copy()
    cleaned_df['animal_id'] = cleaned_df['animal_id'].astype(int)

    # Safe date handling (invalid formats turn into NaT, which we drop)
    cleaned_df['log_timestamp'] = pd.to_datetime(cleaned_df['log_timestamp'], errors='coerce')
    cleaned_df = cleaned_df.dropna(subset=['log_timestamp'])

    # Target biological outliers (cows cannot survive below 35℃ or above 42℃)
    cleaned_df['body_temp_c'] = np.where(
        (cleaned_df['body_temp_c'] < 35.0) | (cleaned_df['body_temp_c'] > 42.0),
        np.nan,
        cleaned_df['body_temp_c']
    )

    # Calculate a clean baseline average temperature for the healthy herd members
    herd_avg_temp = round(cleaned_df['body_temp_c'].mean(), 2)

    # Impute the sensor errors with the herd baseline average
    cleaned_df['body_temp_c'] = cleaned_df['body_temp_c'].fillna(herd_avg_temp)

    # 3. LOADING PREPARATION
    print(f"Transformation complete. {len(cleaned_df)} records structured successfully.")
    print(f"Herd baseline temperature calibrated to: {herd_avg_temp}℃")

    # Preview what would go into the SQL database
    print("\n----- Cleaned Data Preview -----")
    print(cleaned_df.head(15))

     # In a real environment, you would use SQLAchemy to push to the database:
    # cleaned_df.to_sql('fact_sensor_logs', con=db_engine, if_exists='append', index=False)

    # Save the staging output locally for verification
    cleaned_df.to_csv("cleaned_livestock_data.csv", index=False)
    print("\nCleaned data staged at 'cleaned_livestock_data.csv'")


if __name__ == "__main__":
    run_livestock_etl()
