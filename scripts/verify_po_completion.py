import pandas as pd

f = 'Synthetic_Production_Data_Sorted.xlsx'
print(f"Inspecting {f}...")

df_po = pd.read_excel(f, sheet_name='Fact_PO')

# Check Empty Dates
missing = df_po['tanggal_selesai'].isna().sum()
print(f"Missing Date Selesai: {missing}")

# Check Logic (End >= Start)
df_po['tanggal_mulai'] = pd.to_datetime(df_po['tanggal_mulai'])
df_po['tanggal_selesai'] = pd.to_datetime(df_po['tanggal_selesai'])

invalid = df_po[df_po['tanggal_selesai'] < df_po['tanggal_mulai']]
print(f"Invalid Dates (End < Start): {len(invalid)}")

if len(invalid) > 0:
    print(invalid[['po_id', 'tanggal_mulai', 'tanggal_selesai']].head())

print("Sample Dates:")
print(df_po[['po_id', 'tanggal_mulai', 'tanggal_selesai']].head())
