import pandas as pd

f = 'Synthetic_Production_Data_MultiBatch.xlsx'
print(f"Inspecting {f}...")

df = pd.read_excel(f, sheet_name='Fact_Produksi')

# Group by Worker/Day
daily_output = df.groupby(['tanggal', 'nama_penjahit'])['qty_dihasilkan'].sum()
daily_batches = df.groupby(['tanggal', 'nama_penjahit'])['po_id'].nunique()

print("\n--- Minimum Capacity Check (>= 30) ---")
min_output = daily_output.min()
max_output = daily_output.max()
avg_output = daily_output.mean()
underperformers = daily_output[daily_output < 30]

print(f"Min Output: {min_output}")
print(f"Max Output: {max_output}")
print(f"Avg Output: {avg_output:.1f}")
print(f"Records < 30: {len(underperformers)}")

if len(underperformers) > 0:
    print(underperformers.head())

print("\n--- Batching Check (Multi-Tasking) ---")
multi_batch = daily_batches[daily_batches > 1]
print(f"Worker-Days with >1 Batch: {len(multi_batch)} / {len(daily_output)} ({len(multi_batch)/len(daily_output)*100:.1f}%)")
