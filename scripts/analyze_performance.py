import pandas as pd

# File
f = 'Synthetic_Production_Data_All_Finished.xlsx'
print(f"Analyzing {f}...\n")

# Load Production Data
df = pd.read_excel(f, sheet_name='Fact_Produksi')
df_master = pd.read_excel(f, sheet_name='Dim_Produk')

# Map SKU to Name for better readability
sku_map = dict(zip(df_master['SKU_Produk'], df_master['Nama_Produk']))

# --- 1. Total & Average Output per Tailor ---
print("--- 3. Jumlah produk yang dihasilkan oleh setiap penjahit (Total Output) ---")
# Group by Worker
worker_stats = df.groupby('nama_penjahit').agg(
    Total_Qty=('qty_dihasilkan', 'sum'),
    Days_Worked=('tanggal', 'nunique'),
    Tasks_Count=('po_id', 'count')
).reset_index()

# Calculate Speed (Avg Qty per Day Worked)
worker_stats['Avg_Qty_Per_Day'] = worker_stats['Total_Qty'] / worker_stats['Days_Worked']

# Sort by Total
worker_stats_sorted = worker_stats.sort_values('Total_Qty', ascending=False)
print(worker_stats_sorted[['nama_penjahit', 'Total_Qty', 'Days_Worked', 'Avg_Qty_Per_Day']].to_string(index=False))

# --- 2. Best & Worst Performers ---
print("\n--- 4. Penjahit Kinerja Terbaik & Terburuk (Berdasarkan Rata-rata/Hari) ---")
# Rank by Speed
ranked_speed = worker_stats.sort_values('Avg_Qty_Per_Day', ascending=False)

best = ranked_speed.iloc[0]
worst = ranked_speed.iloc[-1]

print(f"TERBAIK: {best['nama_penjahit']} ({best['Avg_Qty_Per_Day']:.1f} unit/hari)")
print(f"TERBURUK: {worst['nama_penjahit']} ({worst['Avg_Qty_Per_Day']:.1f} unit/hari)")


# --- 3. Average Speed per Product Type ---
print("\n--- 2. Waktu rata-rata per jenis produk (Output per Hari) ---")
# Group by SKU
product_stats = df.groupby('produk_id').agg(
    Avg_Daily_Output=('qty_dihasilkan', 'mean'), # Mean of daily logs
    Total_Produced=('qty_dihasilkan', 'sum')
).reset_index()

# Add Product Name (First 30 chars)
product_stats['Nama_Produk'] = product_stats['produk_id'].map(sku_map).str[:40]

# Sort by Speed (Slowest to Fastest)
# Low output = Hard to make?
product_stats_sorted = product_stats.sort_values('Avg_Daily_Output')

print("Top 5 Tercepat (Mudah):")
print(product_stats_sorted.tail(5)[['produk_id', 'Nama_Produk', 'Avg_Daily_Output']].to_string(index=False))
print("\nTop 5 Terlambat (Sulit):")
print(product_stats_sorted.head(5)[['produk_id', 'Nama_Produk', 'Avg_Daily_Output']].to_string(index=False))


# --- 4. Average "Time" per Product (Inverted Speed) ---
print("\n--- 1. Rata-rata waktu untuk menyelesaikan produk ---")
# Global Average Speed
global_avg_speed = worker_stats['Avg_Qty_Per_Day'].mean() 
# Time per Unit = 1 Day / Units
avg_time_per_unit = 1 / global_avg_speed
print(f"Rata-rata Global Output Penjahit: {global_avg_speed:.1f} unit/hari")
print(f"Est. Waktu per Unit: {avg_time_per_unit:.3f} hari")

# --- 5. Save to New Excel File ---
file_out = 'Synthetic_Production_Data_All_Finished_Analyzed.xlsx'
print(f"\nSaving full dataset to {file_out}...")

# Read original sheets again to ensure we have them all
xls = pd.ExcelFile(f)
sheet_dict = {sheet_name: xls.parse(sheet_name) for sheet_name in xls.sheet_names}

# Add new sheets
sheet_dict['Analisa_Penjahit'] = worker_stats_sorted
sheet_dict['Analisa_Produk'] = product_stats_sorted

# Save all
with pd.ExcelWriter(file_out, engine='openpyxl') as writer:
    for sheet_name, df_sheet in sheet_dict.items():
        df_sheet.to_excel(writer, sheet_name=sheet_name, index=False)

print(f"Done. Saved to {file_out} with added analysis sheets.")
