import pandas as pd
f = 'Synthetic_Production_Data_Sorted.xlsx'
print(f"Inspecting {f}...")

df_prod = pd.read_excel(f, sheet_name='Fact_Produksi')
df_po = pd.read_excel(f, sheet_name='Fact_PO')

# Merge
df_merged = pd.merge(df_prod, df_po[['po_id', 'tanggal_mulai']], on='po_id')
df_merged['tanggal_mulai'] = pd.to_datetime(df_merged['tanggal_mulai'])
df_merged['tanggal_prod'] = pd.to_datetime(df_merged['tanggal'])

# Check Lag
df_merged['lag_days'] = (df_merged['tanggal_prod'] - df_merged['tanggal_mulai']).dt.days

print("\n--- Strict Lead Time Check (>= 3 Days) ---")
too_early = df_merged[df_merged['lag_days'] < 3]
print(f"Too Early Records (<3 days): {len(too_early)}")
if len(too_early) > 0:
    print(too_early[['po_id', 'tanggal_mulai', 'tanggal_prod', 'lag_days']].head())

print(f"Min Lag: {df_merged['lag_days'].min()} days")
print(f"Max Lag: {df_merged['lag_days'].max()} days")
