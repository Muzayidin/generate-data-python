import pandas as pd

try:
    # Try reading with header at row 2 (lines are 0-indexed)
    df = pd.read_excel('FIX 2025.xlsx', sheet_name='Produk List', header=2)
    print("Columns with header=2:", list(df.columns))
    print("First few rows:")
    print(df.head())
except Exception as e:
    print(e)
