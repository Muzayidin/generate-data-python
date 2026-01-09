import pandas as pd

try:
    df = pd.read_excel('FIX 2025.xlsx', sheet_name='Produk List', header=None, nrows=10)
    print(df.values)
except Exception as e:
    print(e)
