import pandas as pd

f = 'FIX 2025.xlsx'
print(f"Inspecting '{f}' - Sheet: Biaya")

# Load Biaya with header 2 (Row 3)
df_biaya = pd.read_excel(f, sheet_name='Biaya', header=2)
print("Columns:", df_biaya.columns.tolist())
print(df_biaya.head(10))

# Also inspect Productivity to check Dates and Worker Counts
print("\n--- Sheet: Produktivitas Penjahit ---")
df_prod = pd.read_excel(f, sheet_name='Produktivitas Penjahit', header=3)
print(df_prod.columns.tolist())
print(df_prod.head())
