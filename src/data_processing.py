# src/data_processing.py

import pandas as pd

def load_and_clean_data(filepath):
    """
    Loads and performs basic cleaning on the logistics data.
    """
    df = pd.read_csv(filepath)
    # Example cleaning: drop rows with missing critical data if any
    # df.dropna(subset=['delivery_city', 'status'], inplace=True)

    # Convert delivery_date to datetime with error handling
    # 'coerce' means that invalid parsing will be set as NaT (Not a Time)
    df['delivery_date'] = pd.to_datetime(df['delivery_date'], errors='coerce')

    # Optional: Drop rows where delivery_date could not be parsed
    # df.dropna(subset=['delivery_date'], inplace=True)

    return df