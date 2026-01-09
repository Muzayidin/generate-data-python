import pandas as pd
from datetime import timedelta

f = 'Synthetic_Production_Data.xlsx'
print(f"Inspecting {f}...")

df_prod = pd.read_excel(f, sheet_name='Fact_Produksi')
df_po = pd.read_excel(f, sheet_name='Fact_PO')

# Check Multi-Worker POs
print("\n--- Multi-Worker PO Check ---")
po_worker_counts = df_prod.groupby('po_id')['penjahit_id'].nunique()
multi_worker_pos = po_worker_counts[po_worker_counts > 1]
print(f"POs with >1 Worker: {len(multi_worker_pos)} / {len(po_worker_counts)}")
print(multi_worker_pos.head())

# Check Deadline Adherence
print("\n--- Deadline Check (Max 30 Days) ---")
# Join with PO Start Date
df_merged = pd.merge(df_prod, df_po[['po_id', 'tanggal_mulai']], on='po_id')
df_merged['tanggal_mulai'] = pd.to_datetime(df_merged['tanggal_mulai'])
df_merged['tanggal_prod'] = pd.to_datetime(df_merged['tanggal'])
df_merged['lead_time'] = (df_merged['tanggal_prod'] - df_merged['tanggal_mulai']).dt.days

late_orders = df_merged[df_merged['lead_time'] > 30]
print(f"Late Records (>30 days): {len(late_orders)}")
if len(late_orders) > 0:
    print(late_orders[['po_id', 'tanggal_mulai', 'tanggal_prod', 'lead_time']].head())
else:
    print("All orders processed within 30 days.")
    
print(f"Max Lead Time: {df_merged['lead_time'].max()} days")
