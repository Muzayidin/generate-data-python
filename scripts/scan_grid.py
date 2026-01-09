import pandas as pd
file_raw = 'FIX 2025.xlsx'
df = pd.read_excel(file_raw, sheet_name='Produktivitas Penjahit', header=None, nrows=10)
print("Grid Scan:")
for r in range(len(df)):
    row_vals = df.iloc[r].astype(str).tolist()
    # Print non-nan values with index
    valid_cells = [(i, v) for i, v in enumerate(row_vals) if v.lower() != 'nan']
    if valid_cells:
        print(f"Row {r}: {valid_cells}")
