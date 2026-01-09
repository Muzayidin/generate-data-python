import pandas as pd

try:
    df = pd.read_excel('FIX 2025.xlsx', sheet_name='Produk List', nrows=5)
    print("Columns:", list(df.columns))
    print("First few rows:")
    print(df.head())
except Exception as e:
    print(e)
