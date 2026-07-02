import pandas as pd
import os

buffer_dir = "./buffer"
files = [f for f in os.listdir(buffer_dir) if f.endswith('.parquet')]

if files:
    latest_file = max(files, key=lambda x: os.path.getctime(os.path.join(buffer_dir, x)))
    df = pd.read_parquet(os.path.join(buffer_dir, latest_file))
    
    print(f"--- Reading {latest_file} ---")
    print(df[['name', 'trace_id', 'duration_ns', 'attributes']].head())
else:
    print("No Parquet files found. Run app.py first.")