import pandas as pd
import numpy as np

# Config
file_path = 'Synthetic_Production_Data_All_Finished.xlsx'
print(f"Updating {file_path}...")

# 1. Load Data
# Load all sheets to preserve them
xls = pd.ExcelFile(file_path)
df_master = pd.read_excel(xls, 'Dim_Produk')
df_workers = pd.read_excel(xls, 'Dim_Penjahit')
df_po = pd.read_excel(xls, 'Fact_PO')
df_prod = pd.read_excel(xls, 'Fact_Produksi')

# 2. Calculate Completion Dates
print("Calculating completion dates...")
# Group production by PO and find max date
completion_dates = df_prod.groupby('po_id')['tanggal'].max().reset_index()
completion_dates.rename(columns={'tanggal': 'actual_end_date'}, inplace=True)

# 3. Update Fact_PO
# Merge to map dates
print("Updating Fact_PO...")
df_po = pd.merge(df_po, completion_dates, on='po_id', how='left')

# Update tanggal_selesai
# Ensure format is Date object
df_po['actual_end_date'] = pd.to_datetime(df_po['actual_end_date']).dt.date
df_po['tanggal_selesai'] = df_po['actual_end_date']

# Drop helper column
df_po.drop(columns=['actual_end_date'], inplace=True)

# Verify update
filled = df_po['tanggal_selesai'].notna().sum()
total = len(df_po)
print(f"Filled {filled}/{total} completion dates.")

# 4. Save
print("Saving...")
with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
    df_master.to_excel(writer, sheet_name='Dim_Produk', index=False)
    df_workers.to_excel(writer, sheet_name='Dim_Penjahit', index=False)
    df_po.to_excel(writer, sheet_name='Fact_PO', index=False)
    df_prod.to_excel(writer, sheet_name='Fact_Produksi', index=False)

print("Done.")
