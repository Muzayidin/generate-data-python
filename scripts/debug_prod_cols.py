import pandas as pd
file_raw = 'FIX 2025.xlsx'
df = pd.read_excel(file_raw, sheet_name='Produktivitas Penjahit', header=3)
print("Columns Found at Row 3:")
print(df.columns.tolist())
print(df.head(2))
