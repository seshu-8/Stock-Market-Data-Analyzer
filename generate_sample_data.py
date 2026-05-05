"""
generate_sample_data.py
-----------------------
Run this script to generate realistic sample CSV data
for testing the analyzer completely offline.

Usage:
    python generate_sample_data.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from data_fetcher import generate_sample_csv

if __name__ == "__main__":
    path = generate_sample_csv("data")
    print(f"\n✅  Sample data ready: {path}")
    print("   Now run:  python main.py --csv data/SAMPLE_AAPL_data.csv --ticker AAPL")
