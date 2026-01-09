import pandas as pd

f = 'Synthetic_Production_Data_Sorted.xlsx'
print(f"Inspecting {f}...")

df_prod = pd.read_excel(f, sheet_name='Fact_Produksi')

# 1. Check Sorting
print("\n--- Sort Order Check ---")
print(df_prod[['tanggal', 'nama_penjahit', 'po_id']].head(10))

# 2. Check Multi-Tasking (Same Worker, Same Date, Multiple POs)
print("\n--- Multi-Tasking Check ---")
daily_counts = df_prod.groupby(['tanggal', 'nama_penjahit']).size()
multi_taskers = daily_counts[daily_counts > 1]
print(f"Worker-Days with Multiple Products: {len(multi_taskers)} / {len(daily_counts)}")
if len(multi_taskers) > 0:
    print(multi_taskers.head())
    
# 3. Check Capacity Usage (Total Qty per Worker per Day)
print("\n--- Capacity Check ---")
daily_qty = df_prod.groupby(['tanggal', 'nama_penjahit'])['qty_dihasilkan'].sum()
print(f"Avg Daily Output: {daily_qty.mean():.1f}")
print(f"Min Daily Output: {daily_qty.min()}")
print(f"Max Daily Output: {daily_qty.max()}")
