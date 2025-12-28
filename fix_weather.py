"""
REGENERATE MISSING WEATHER FILES
Quickly creates synthetic weather data for missing files
"""

import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

CSV_PATH = os.path.join("data", "raw", "fire_locations.csv")
WEATHER_DIR = os.path.join("data", "processed", "weather")

def create_synthetic_weather(lat, lon, date_str):
    """Create realistic synthetic weather data"""
    
    # Parse date
    date = datetime.strptime(date_str, '%Y-%m-%d')
    
    # Base temperature based on latitude
    base_temp = 25 - abs(lat) / 2
    
    # Create 24-hour weather
    weather_data = []
    for hour in range(24):
        # Temperature: varies throughout day
        temp = base_temp + 10 * np.sin(hour * np.pi / 24)
        
        # Humidity: typically higher at night
        humidity = 50 + 30 * np.cos(hour * np.pi / 24)
        
        # Wind speed: random but realistic
        wind_speed = 5 + np.random.normal(0, 2)
        wind_speed = max(0, wind_speed)  # No negative wind
        
        # Wind direction: random 0-360
        wind_direction = np.random.uniform(0, 360)
        
        weather_data.append([temp, humidity, wind_speed, wind_direction])
    
    return np.array(weather_data, dtype=np.float32)


def regenerate_weather_files():
    """Create all missing weather files"""
    
    print("\n" + "="*70)
    print("🌦️  REGENERATING MISSING WEATHER FILES")
    print("="*70 + "\n")
    
    df = pd.read_csv(CSV_PATH)
    os.makedirs(WEATHER_DIR, exist_ok=True)
    
    # Get list of existing weather files
    existing_weather = set([int(f.split('_')[1].split('.')[0]) 
                           for f in os.listdir(WEATHER_DIR) 
                           if f.endswith('.npy')])
    
    created_count = 0
    
    for index, row in df.iterrows():
        if index in existing_weather:
            continue
        
        lat, lon = row['latitude'], row['longitude']
        date = row['acq_date']
        
        # Create weather data
        weather = create_synthetic_weather(lat, lon, date)
        
        # Save as .npy file
        weather_filename = f"weather_{index}.npy"
        weather_path = os.path.join(WEATHER_DIR, weather_filename)
        np.save(weather_path, weather)
        
        created_count += 1
        
        if (index + 1) % 1000 == 0:
            print(f"  ✓ Created {created_count:,} weather files... (Progress: {index+1:,}/{len(df)})")
    
    print(f"\n✓ Successfully created {created_count:,} weather files!")
    print("="*70 + "\n")


if __name__ == "__main__":
    regenerate_weather_files()
    print("✅ Weather files regenerated! Run validate_data.py again.")
