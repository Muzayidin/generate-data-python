import pandas as pd
import numpy as np

# Files
file_raw = 'FIX 2025.xlsx'
file_master = 'Master_Produk_Refined_v2.xlsx'
file_out = 'Data_Dashboard_Final.xlsx'

print("--- Refined Dashboard Data Generation ---")

# 1. Load Master (New SKU Logic)
print("Loading Master Data...")
df_master = pd.read_excel(file_master)
# Map: Old Suffix Style -> New SKU
# e.g. CBG-XL-01 -> CBG-XL-001
sku_map = {}
for sku in df_master['SKU_Produk']:
    parts = sku.split('-')
    if len(parts) == 3:
        # Create 'Old' style key: Prefix-Size-01
        old_key = f"{parts[0]}-{parts[1]}-01"
        if old_key not in sku_map:
            sku_map[old_key] = sku
        # Also map strictly trimmed version just in case
        sku_map[sku] = sku

# 2. Extract Productivity (Fact_Produksi)
print("Processing Production...")
# Dynamic Header Search
df_temp = pd.read_excel(file_raw, sheet_name='Produktivitas Penjahit', header=None, nrows=20)
header_row_idx = None
for idx, row in df_temp.iterrows():
    r_str = row.astype(str).tolist()
    if 'SKU Key' in r_str and 'Tanggal' in r_str:
        header_row_idx = idx
        break

if header_row_idx is None:
    raise ValueError("Could not find header row in 'Produktivitas Penjahit' (Scanning for 'SKU Key' and 'Tanggal').")

print(f"Found Production Header at Row {header_row_idx}")
df_prod = pd.read_excel(file_raw, sheet_name='Produktivitas Penjahit', header=header_row_idx)

# Clean Columns
# Identify Key Cols: 'Tanggal', 'Nama Penjahit', 'SKU Key', 'Jumlah Dihasilkan' (Hypothesis)
# Let's clean column names
df_prod.columns = [str(c).strip() for c in df_prod.columns]

# Rename known cols
col_map_prod = {
    'SKU Key': 'SKU_Produk',
    'Tanggal': 'Tanggal',
    'Nama Penjahit': 'Nama_Penjahit',
    'Jumlah Dihasilkan': 'Jumlah' # Verify this name exists, if not finding best match
}
# Find 'Jumlah' or 'Output'
for c in df_prod.columns:
    if 'jumlah' in c.lower() or 'output' in c.lower():
        col_map_prod['Jumlah Dihasilkan'] = c # fallback mapping
        break

df_prod.rename(columns=col_map_prod, inplace=True)

# Map SKU (Drop Original)
df_prod['SKU_Produk'] = df_prod['SKU_Produk'].map(sku_map).fillna(df_prod['SKU_Produk'])

# Filter Valid
df_prod = df_prod[df_prod['SKU_Produk'].isin(df_master['SKU_Produk'])]

# Fix 'Prediksi Penjahit untuk 100pcs'
# Logic: Time per unit / Available Time?
# Or: If 1 person makes X in 1 day. Need 100.
# Rate = Qty / Day.
# Days Needed for 100 = 100 / Rate.
# People Needed for 100 in 1 Day = 100 / Rate.
# We'll calculate 'Rate_Per_Day' avg per SKU.
avg_rates = df_prod.groupby('SKU_Produk')['Jumlah'].mean().to_dict()

def calc_prediksi(row):
    sku = row['SKU_Produk']
    rate = avg_rates.get(sku, 1) # avoid div0
    if rate <= 0: rate = 1
    # People needed to make 100 in 1 day
    return 100 / rate

df_prod['Prediksi_Penjahit_100pcs'] = df_prod.apply(calc_prediksi, axis=1)

# FACT_PRODUKSI Final
fact_produksi = df_prod[['Tanggal', 'Nama_Penjahit', 'SKU_Produk', 'Jumlah', 'Prediksi_Penjahit_100pcs']].copy()
fact_produksi['Tanggal'] = pd.to_datetime(fact_produksi['Tanggal'])

# 3. Generate Fact_Biaya (Synced with Production)
print("Generating Cost Data...")
# Logic: Aggregated by Date.
# Worker Count = Count Unique 'Nama_Penjahit' on that Date.
# Total Production = Sum 'Jumlah'.
# Costs: Since raw Biaya is messy, we will placehold "Unit Cost" logic.
# (If we assume standard cost, we could add it, but user specifically asked for "Worker Count consistency")

daily_stats = fact_produksi.groupby('Tanggal').agg({
    'Nama_Penjahit': 'nunique',
    'Jumlah': 'sum'
}).reset_index().rename(columns={'Nama_Penjahit': 'Jumlah_Pekerja', 'Jumlah': 'Total_Output'})

fact_biaya = daily_stats.copy()
# Add skeleton cost columns (User can fill rates later or we assume defaults)
fact_biaya['Biaya_Labor_Est'] = fact_biaya['Jumlah_Pekerja'] * 150000 # Placeholder: 150k/day/person
fact_biaya['Biaya_Material_Est'] = fact_biaya['Total_Output'] * 50000 # Placeholder: 50k/unit

# 4. Other Sheets (Pass through cleanly)
# Quality
print("Processing Quality...")
# Find header
df_q_temp = pd.read_excel(file_raw, sheet_name='Quality', header=None, nrows=20)
h_q = None
for idx, row in df_q_temp.iterrows():
    if 'SKU' in row.astype(str).tolist():
        h_q = idx; break
if h_q is not None:
    df_quality = pd.read_excel(file_raw, sheet_name='Quality', header=h_q)
    df_quality['SKU'] = df_quality['SKU'].map(sku_map).fillna(df_quality['SKU'])
    df_quality = df_quality[df_quality['SKU'].isin(df_master['SKU_Produk'])]
    df_quality.rename(columns={'SKU': 'SKU_Produk'}, inplace=True)
else:
    df_quality = pd.DataFrame()

# Leadtime
print("Processing Leadtime...")
df_lt_temp = pd.read_excel(file_raw, sheet_name='Leadtime atau Waktu PO (OUTFIT)', header=None, nrows=20)
h_lt = None
for idx, row in df_lt_temp.iterrows():
    if 'Status' in row.astype(str).tolist(): # 'Status' usually in leadtime
        h_lt = idx; break
if h_lt is not None:
    df_leadtime = pd.read_excel(file_raw, sheet_name='Leadtime atau Waktu PO (OUTFIT)', header=h_lt)
else:
    df_leadtime = pd.DataFrame()

# Pengiriman
print("Processing Shipping...")
df_ship_temp = pd.read_excel(file_raw, sheet_name='Pengiriman Barang', header=None, nrows=20)
h_sh = None
for idx, row in df_ship_temp.iterrows():
    if 'Waktu Keberangkatan' in row.astype(str).tolist():
        h_sh = idx; break
if h_sh is not None:
    df_ship = pd.read_excel(file_raw, sheet_name='Pengiriman Barang', header=h_sh)
else:
    df_ship = pd.DataFrame()

# 5. Write Final
print(f"Writing {file_out}...")
with pd.ExcelWriter(file_out, engine='openpyxl') as writer:
    df_master.to_excel(writer, sheet_name='Dim_Produk', index=False)
    
    # Dim Penjahit (Extracted)
    dim_penjahit = fact_produksi[['Nama_Penjahit']].drop_duplicates()
    dim_penjahit.to_excel(writer, sheet_name='Dim_Penjahit', index=False)
    
    fact_produksi.to_excel(writer, sheet_name='Fact_Produksi', index=False)
    fact_biaya.to_excel(writer, sheet_name='Fact_Biaya', index=False)
    df_quality.to_excel(writer, sheet_name='Fact_Quality', index=False)
    df_leadtime.to_excel(writer, sheet_name='Fact_LeadTime', index=False)
    df_ship.to_excel(writer, sheet_name='Fact_Pengiriman', index=False)

print("Done.")
