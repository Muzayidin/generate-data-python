import pandas as pd
f = 'FIX 2025.xlsx'
df = pd.read_excel(f, sheet_name='Produktivitas Penjahit', header=3)
# Col 11 is SKU based on previous checks
cols = df.columns.tolist()
sku_col = cols[11] if len(cols)>11 else None
print(f"Raw SKUs in Productivity (Col {sku_col}):")
if sku_col:
    print(df[sku_col].unique()[:20])
