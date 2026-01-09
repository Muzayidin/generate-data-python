import pandas as pd
file_raw = 'FIX 2025.xlsx'
df = pd.read_excel(file_raw, sheet_name='Produktivitas Penjahit', header=None)
print("Row 9 (Data) values:")
print(df.iloc[9].tolist())
