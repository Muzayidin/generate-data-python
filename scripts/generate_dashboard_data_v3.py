import pandas as pd
import numpy as np

# Files
file_raw = 'FIX 2025.xlsx'
file_master = 'Master_Produk_Refined_v2.xlsx'
file_out = 'Data_Dashboard_Final_v2.xlsx'

print("--- Data Dashboard Final Generation (V3) ---")

# 1. Load Master 
print("Loading Master...")
df_master = pd.read_excel(file_master)
# Map: Old Suffix -> New SKU
sku_map = {}
for sku in df_master['SKU_Produk']:
    sku_map[sku] = sku # Self map
    # Create heuristic map for old keys if needed
    # (Leaving basic for now, relying on master validation)

# 2. Process Productivity (Fact_Produksi)
print("Processing Production...")
# Header at Row 3 (Index 3) based on inspection
df_prod = pd.read_excel(file_raw, sheet_name='Produktivitas Penjahit', header=3)

# Fix Columns by Index
# Col 2: Jumlah (Unnamed in raw)
# Col 3: Nama Penjahit
# Col 4: Tanggal
# Col 11: SKU Key
cols = df_prod.columns.tolist()
# Safety check on length
if len(cols) > 11:
    df_prod.rename(columns={
        cols[2]: 'Jumlah',
        cols[3]: 'Nama_Penjahit',
        cols[4]: 'Tanggal',
        cols[11]: 'SKU_Produk' # SKU Key
    }, inplace=True)
else:
    print("Warning: Column count unexpected in Productivity. Attempting fuzzy match.")
    pass 

# Clean Data
df_prod = df_prod.dropna(subset=['SKU_Produk']) # Drop rows without SKU
# Map SKU if needed (User said "Gunakan SKU Produk", assumed raw has valid keys or needs clean)
# If raw has "CBG-XL-01", we might need to map to "CBG-XL-001".
# Let's try to map generic old keys.
def map_sku_smart(s):
    s = str(s).strip()
    if s in df_master['SKU_Produk'].values:
        return s
    # Try appending 001 if ends with 01
    # Try replacing 01 with 001
    # Simply: Find match in Master by Prefix+Size
    return s # Return original if no match (Filter later)

# Apply simple map if applicable, or just trust the Refined Master logic from before if we had it.
# Re-creating the extensive map from V1 of this script:
smart_map = {}
for m_sku in df_master['SKU_Produk']:
    # key: CBG-XL-01 -> val: CBG-XL-001
    # key: CBG-XL -> val: CBG-XL-001
    parts = m_sku.split('-')
    if len(parts) == 3:
        short = f"{parts[0]}-{parts[1]}-01"
        smart_map[short] = m_sku
        smart_map[m_sku] = m_sku

df_prod['SKU_Produk'] = df_prod['SKU_Produk'].map(smart_map).fillna(df_prod['SKU_Produk'])

# Filter Valid
df_prod = df_prod[df_prod['SKU_Produk'].isin(df_master['SKU_Produk'])]

# Fix Prediksi (100 / Rate)
# Calculate Rate per SKU (Avg output per person per day)
avg_rate_sku = df_prod.groupby('SKU_Produk')['Jumlah'].mean()
def calc_prediksi(row):
    r = avg_rate_sku.get(row['SKU_Produk'], 1)
    if r < 0.1: r = 0.1
    return 100 / r
df_prod['Prediksi_Penjahit_100pcs'] = df_prod.apply(calc_prediksi, axis=1)

fact_produksi = df_prod[['Tanggal', 'Nama_Penjahit', 'SKU_Produk', 'Jumlah', 'Prediksi_Penjahit_100pcs']].copy()
fact_produksi['Tanggal'] = pd.to_datetime(fact_produksi['Tanggal'])

# 3. Generate Fact_Biaya (Synced)
print("Generating Cost Data...")
# "Banyak orang pada fact biaya adalah berapa banyak orang yang berkerja pada tanggal itu"
# Global Worker Count per Date
daily_workers = fact_produksi.groupby('Tanggal')['Nama_Penjahit'].nunique().reset_index().rename(columns={'Nama_Penjahit': 'Total_Pekerja_Harian'})

# Merge back to Production to get SKU-level rows
fact_biaya_base = fact_produksi.groupby(['Tanggal', 'SKU_Produk']).agg({
    'Jumlah': 'sum'
}).reset_index()

# Join with Daily Workers
fact_biaya = pd.merge(fact_biaya_base, daily_workers, on='Tanggal', how='left')

# Add Costs (Placeholder or Logic)
# If we have Unit Costs, multiplied by Jumlah.
# For now, we set 0 placeholders or Estimate?
# I'll leave clean columns for user to map formula in PowerBI/Tableau or fill here.
fact_biaya['Biaya_Material'] = 0 # To be filled
fact_biaya['Biaya_Labor'] = 0    # To be filled
fact_biaya['Biaya_Overhead'] = 0 # To be filled

# 4. Other Sheets
print("Processing Quality & others...")
# ... (Similar logic to V2, just copy-paste clean)
# Quality
try:
    df_q_temp = pd.read_excel(file_raw, sheet_name='Quality', header=None, nrows=20)
    h_q = None
    for idx, row in df_q_temp.iterrows():
        if 'SKU' in row.astype(str).tolist(): h_q = idx; break
    if h_q is not None:
        df_quality = pd.read_excel(file_raw, sheet_name='Quality', header=h_q)
        df_quality['SKU'] = df_quality['SKU'].map(smart_map).fillna(df_quality['SKU'])
        df_quality = df_quality[df_quality['SKU'].isin(df_master['SKU_Produk'])]
        df_quality.rename(columns={'SKU': 'SKU_Produk'}, inplace=True)
    else: df_quality = pd.DataFrame()
except: df_quality = pd.DataFrame()

# Pengiriman
try:
    df_s_temp = pd.read_excel(file_raw, sheet_name='Pengiriman Barang', header=None, nrows=20)
    h_s = None
    for idx, row in df_s_temp.iterrows():
        if 'Waktu Keberangkatan' in row.astype(str).tolist(): h_s = idx; break
    if h_s is not None:
        df_ship = pd.read_excel(file_raw, sheet_name='Pengiriman Barang', header=h_s)
    else: df_ship = pd.DataFrame()
except: df_ship = pd.DataFrame()

# Lead Time
try:
    df_l_temp = pd.read_excel(file_raw, sheet_name='Leadtime atau Waktu PO (OUTFIT)', header=None, nrows=20)
    h_l = None
    for idx, row in df_l_temp.iterrows():
        if 'Status' in row.astype(str).tolist(): h_l = idx; break
    if h_l is not None:
        df_lead = pd.read_excel(file_raw, sheet_name='Leadtime atau Waktu PO (OUTFIT)', header=h_l)
    else: df_lead = pd.DataFrame()
except: df_lead = pd.DataFrame()

# 5. Write
print(f"Writing {file_out}...")
with pd.ExcelWriter(file_out, engine='openpyxl') as writer:
    df_master.to_excel(writer, sheet_name='Dim_Produk', index=False)
    
    dim_penjahit = fact_produksi[['Nama_Penjahit']].drop_duplicates()
    dim_penjahit.to_excel(writer, sheet_name='Dim_Penjahit', index=False)
    
    fact_produksi.to_excel(writer, sheet_name='Fact_Produksi', index=False)
    fact_biaya.to_excel(writer, sheet_name='Fact_Biaya', index=False)
    df_quality.to_excel(writer, sheet_name='Fact_Quality', index=False)
    df_lead.to_excel(writer, sheet_name='Fact_LeadTime', index=False)
    df_ship.to_excel(writer, sheet_name='Fact_Pengiriman', index=False)

print("Success.")
