import pandas as pd

f = 'Synthetic_Production_Data_All_Finished_Analyzed.xlsx'
print(f"Inspecting {f}...")

df = pd.read_excel(f, sheet_name='Fact_Produksi')

# Group by Worker/Day
daily_output = df.groupby(['tanggal', 'nama_penjahit'])['qty_dihasilkan'].sum()

print("\n--- Minimum Capacity Check (>= 30 per Day) ---")
underperformers = daily_output[daily_output < 30]

print(f"Records < 30: {len(underperformers)}")

if len(underperformers) > 0:
    print(underperformers.head(20))
    print("\nSample Details for Underperformers:")
    for (date, name), qty in underperformers.head(5).items():
        # Get rows for this worker-day
        rows = df[(df['tanggal'] == date) & (df['nama_penjahit'] == name)]
        print(f"\n{date} - {name} (Total: {qty}):")
        print(rows[['po_id', 'qty_dihasilkan']])
else:
    print("No underperformance found based on 'Sum per Day'.")
