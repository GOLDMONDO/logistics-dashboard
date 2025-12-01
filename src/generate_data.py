# src/generate_data.py (actualizado parcialmente para añadir coordenadas)

# ... (imports anteriores)
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from pathlib import Path

def generate_sample_data(num_records=1000):
    """
    Generates sample logistics data.
    """
    # Define cities with simulated coordinates (latitude, longitude)
    city_coords = {
        'New York': (40.7128, -74.0060),
        'Los Angeles': (34.0522, -118.2437),
        'Chicago': (41.8781, -87.6298),
        'Houston': (29.7604, -95.3698),
        'Phoenix': (33.4484, -112.0740),
        'Philadelphia': (39.9526, -75.1652),
        'San Antonio': (29.4241, -98.4936),
        'San Diego': (32.7157, -117.1611)
    }

    cities = list(city_coords.keys()) # Extrae solo los nombres
    vehicles = ['Truck_01', 'Truck_02', 'Truck_03', 'Van_01', 'Van_02', "Mot1"]
    statuses = ['In Transit', 'Delivered', 'Delayed', 'Processing', 'Shipped']

    # --- Generación de datos ---
    data = {
        'order_id': [f'ORD{i:05d}' for i in range(1, num_records + 1)],
        'delivery_city': [random.choice(cities) for _ in range(num_records)],
        'vehicle_assigned': [random.choice(vehicles) for _ in range(num_records)],
        'status': [random.choice(statuses) for _ in range(num_records)],
        'estimated_delivery_time': [np.random.normal(loc=2, scale=0.5) for _ in range(num_records)],
        'actual_delivery_time': [np.random.normal(loc=2, scale=0.5) if random.random() > 0.1 else np.random.normal(loc=3, scale=0.8) for _ in range(num_records)],
        'warehouse_efficiency_score': [random.uniform(70, 100) for _ in range(num_records)],
        'stock_issue_flag': [1 if random.random() < 0.05 else 0 for _ in range(num_records)],
        'delivery_date': [datetime.now() - timedelta(days=random.randint(0, 30)) for _ in range(num_records)]
    }

    df = pd.DataFrame(data)
    df['estimated_delivery_time'] = np.abs(df['estimated_delivery_time'])
    df['actual_delivery_time'] = np.abs(df['actual_delivery_time'])

    # Asigna latitud y longitud basadas en la ciudad
    df['delivery_lat'] = df['delivery_city'].map(lambda city: city_coords[city][0])
    df['delivery_lon'] = df['delivery_city'].map(lambda city: city_coords[city][1])

    # Determina delay flag
    df['delay_flag'] = (df['actual_delivery_time'] > df['estimated_delivery_time']).astype(int)

    # Save to data folder
    output_path = Path('data') / 'logistics_data.csv'
    df.to_csv(output_path, index=False)
    print(f"Sample logistics data generated and saved to {output_path}")
    print(f"Columns in generated data: {df.columns.tolist()}") # Para verificar que se agregaron lat/lon

if __name__ == "__main__":
    generate_sample_data()
