import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta


def create_messy_agtech_data(num_rows=100):
    np.random.seed(42)
    random.seed(42)

    # Base timestamps over the last 24 hours
    base_time = datetime.now()
    timestamps = [base_time - timedelta(minutes=random.randint(1, 1440)) for _ in range(num_rows)]

    data = {
        # Intentionally leaving some animal_ids missing (NaN) to test extraction drops
        'animal_id': [random.choice([1001, 1002, 1003, 1004, 1005, np.nan]) for _ in range(num_rows)],
        'log_timestamp': [ts.strftime('%Y-%m-%d %H:%M:%S') for ts in timestamps],
        # Rumination time generally ranges from 300-3600 minutes per day
        'rumination_time_mins': np.random.randint(15, 45, num_rows),
        'step_count': np.random.randint(100, 800, num_rows),
        # normal cow temperature is ~38.5 to 39.3. We will inject extreme outliers.
        'body_temp_c': np.round(np.random.normal(38.8, 0.4, num_rows), 2)
    }

    df = pd.DataFrame(data)

    # INJECT ANOMALIES (Testing ground for your ETL scripts)
    # 1. Messy string dates in a few rows to force parsing errors
    df.loc[12, 'body_temp_c'] = 99.90
    df.loc[45, 'body_temp_c'] = 0.00
    df.loc[72, 'body_temp_c'] = 10.50

    # Save file
    df.to_csv("raw_iot_collars.csv", index=False)
    print("Successfully generated 'raw_iot_collars_csv' with 100 rows of messy livestock telemetry data!")


if __name__ == "__main__":
    create_messy_agtech_data()
