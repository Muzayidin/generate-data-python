import pandas as pd
file_raw = 'FIX 2025.xlsx'
df = pd.read_excel(file_raw, sheet_name='Produktivitas Penjahit', header=None)
print("Row 3 values:")
print(df.iloc[3].tolist())
