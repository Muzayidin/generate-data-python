import pandas as pd

f = 'FIX 2025.xlsx'
try:
    print("--- Notes ---")
    df = pd.read_excel(f, sheet_name='Notes', header=None)
    print(df)
except Exception as e:
    print(e)
