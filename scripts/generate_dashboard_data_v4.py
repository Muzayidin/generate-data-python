import pandas as pd
import numpy as np

# Files
file_raw = 'FIX 2025.xlsx'
file_master = 'Master_Produk_Refined_v2.xlsx'
file_out = 'Data_Dashboard_Final.xlsx'

print("--- Data Dashboard Final Generation (Strict Schema) ---")

# 1. Load Master 
print("Loading Master...")
df_master = pd.read_excel(file_master)
sku_list = df_master['SKU_Produk'].unique()

# Map: Old Suffix -> New SKU (Heuristic)
sku_map = {}
for sku in sku_list:
    sku_map[sku] = sku
    parts = sku.split('-')
    if len(parts) == 3:
        prefix, size, color = parts[0], parts[1], parts[2]
        # Handle '01' vs '001'
        # Prod uses 'CBG-XL-01'. Master 'CBG-XL-001'.
        # We create logic to map '...-01' to '...-001' matches.
        if color == '001':
             short_key = f"{prefix}-{size}-01"
             sku_map[short_key] = sku
        # If master is '012', map '12' or '012' from prod?
        # Prod seems to consistently use '01' as generic placeholder? 
        # Or maybe it has specific colors too.
        # Let's map strict equality first, then the 01->001 bridge.

# 2. Process Productivity (Fact_Produksi)
print("Processing Production...")
# Header at Row 3 (Index 3)
df_prod = pd.read_excel(file_raw, sheet_name='Produktivitas Penjahit', header=3)

# Fix Columns
cols = df_prod.columns.tolist()
# Identifying cols by position based on previous debug
# Col 2: Jumlah, Col 3: Nama, Col 4: Tanggal, Col 11: SKU
rename_map = {}
if len(cols) > 11:
    rename_map[cols[2]] = 'Jumlah_Output'
    rename_map[cols[3]] = 'ID_Penjahit' # Use Name as ID for now
    rename_map[cols[4]] = 'Tanggal'
    rename_map[cols[11]] = 'SKU_Produk'

df_prod.rename(columns=rename_map, inplace=True)
df_prod = df_prod.dropna(subset=['SKU_Produk'])

# Clean SKU
df_prod['SKU_Produk'] = df_prod['SKU_Produk'].map(sku_map).fillna(df_prod['SKU_Produk'])
df_prod = df_prod[df_prod['SKU_Produk'].isin(sku_list)]
print(f"Fact Produksi Rows: {len(df_prod)}")
if len(df_prod) == 0:
    print("Warning: Fact Produksi is empty! Check SKU Mapping.")
    print("Example Mapped SKUs in Prod:", df_prod['SKU_Produk'].unique()[:5] if len(df_prod)>0 else "None")
    print("Example Master SKUs:", sku_list[:5])
df_prod['Tanggal'] = pd.to_datetime(df_prod['Tanggal'])

# Generate ID_Produksi (Sequential)
df_prod.sort_values(by='Tanggal', inplace=True)
df_prod['ID_Produksi'] = range(1, len(df_prod) + 1)
df_prod['Target_Harian'] = 0 # Placeholder matching schema

# Select Columns for Output
fact_produksi = df_prod[['ID_Produksi', 'Tanggal', 'ID_Penjahit', 'SKU_Produk', 'Jumlah_Output', 'Target_Harian']].copy()


# 3. Generate Fact_Biaya (Synced & Calculated)
print("Generating Cost Data...")
# Logic:
# 1. Daily Unique Workers
daily_worker_counts = fact_produksi.groupby('Tanggal')['ID_Penjahit'].nunique()

# 2. Daily Total Production
daily_total_output = fact_produksi.groupby('Tanggal')['Jumlah_Output'].sum()

# 3. Aggregate Production per SKU per Day
fact_biaya = fact_produksi.groupby(['Tanggal', 'SKU_Produk']).agg({
    'Jumlah_Output': 'sum'
}).reset_index()

# 4. Calculate Allocated Costs
# Assumptions (can be refined by user later):
# Labor Rate: 150,000 per Worker per Day
# Overhead: 1,000,000 per Day (Fixed)
# Material: 50,000 per Unit (Direct)

def calc_daily_costs(row):
    d = row['Tanggal']
    q = row['Jumlah_Output']
    
    # Daily Totals
    workers = daily_worker_counts.get(d, 0)
    total_q = daily_total_output.get(d, 1) # avoid div0
    
    # Total Daily Labor Cost = Workers * Rate
    daily_labor_bill = workers * 150000
    
    # Allocation Fraction = This SKU Qty / Total Day Qty
    fraction = q / total_q
    
    # Costs
    cost_labor = daily_labor_bill * fraction
    cost_material = q * 50000 # Direct
    cost_overhead = 1000000 * fraction # Allocated fixed
    cost_other = 0
    
    return pd.Series([cost_labor, cost_material, cost_overhead, cost_other], index=['Cost_Labor', 'Cost_Material', 'Cost_Overhead', 'Cost_Other'])

cost_cols = ['Cost_Labor', 'Cost_Material', 'Cost_Overhead', 'Cost_Other']
costs_df = fact_biaya.apply(calc_daily_costs, axis=1)
print(f"Generated Costs Shape: {costs_df.shape}")
print(costs_df.head(2))
fact_biaya = pd.concat([fact_biaya, costs_df], axis=1)
print(f"Post-Concat Columns: {fact_biaya.columns.tolist()}")
fact_biaya['Total_Biaya'] = fact_biaya[cost_cols].sum(axis=1)

# Format Fact_Biaya
# ID_Biaya, Periode (Tanggal), SKU, Costs...
fact_biaya.reset_index(drop=True, inplace=True)
fact_biaya['ID_Biaya'] = range(1, len(fact_biaya) + 1)
fact_biaya.rename(columns={'Tanggal': 'Periode'}, inplace=True)
fact_biaya_final = fact_biaya[['ID_Biaya', 'Periode', 'SKU_Produk', 'Cost_Labor', 'Cost_Material', 'Cost_Overhead', 'Cost_Other', 'Total_Biaya']]


# 4. Generate Fact_Prediksi_SDM
print("Generating Prediction Data...")
# Logic: 100 / (Avg Rate per SKU)
# Rate = Avg Output per Person?
# Or simple: Avg Total Output per SKU?
# User prompt: "Prediksi Penjahit untuk 100pcs"
# Real interpretation: How many people needed to make 100pcs in 1 day?
# If 1 person makes 5/day. Then we need 20 people.
# So we need "Avg Output Per Person Per SKU".

# Calculate Avg Output per Transaction (assuming 1 row = 1 person's daily output)
avg_output_per_person_sku = df_prod.groupby('SKU_Produk')['Jumlah_Output'].mean()

prediksi_rows = []
for sku, rate in avg_output_per_person_sku.items():
    if rate < 0.1: rate = 0.1
    people_needed = 100 / rate
    prediksi_rows.append({
        'SKU_Produk': sku,
        'Target_Produksi_Qty': 100,
        'Deadline_Hari': 1,
        'Butuh_Penjahit': int(np.ceil(people_needed))
    })

fact_prediksi = pd.DataFrame(prediksi_rows)
fact_prediksi['ID_Prediksi'] = range(1, len(fact_prediksi) + 1)
fact_prediksi = fact_prediksi[['ID_Prediksi', 'SKU_Produk', 'Target_Produksi_Qty', 'Deadline_Hari', 'Butuh_Penjahit']]


# 5. Passthrough Other Facts (Quality, Leadime, Pengiriman)
# (Keeping simple extraction but aligning cols to Plan)
# Fact_Quality: ID_QC, ID_Batch, SKU_Produk, Total_Diperiksa, Jumlah_Lolos, Jumlah_Cacat, Jumlah_Rework
# Raw has: SKU, Time... (Need to mock or extract what's there)
# Since raw Quality is messy, I will just create a basic placeholder structure 
# populated where possible, to strictly match schema.

# Helper to load and map strict columns
def load_strict_fact(sheet, cols_needed, map_dict={}):
    try:
        # Locate header
        temp = pd.read_excel(file_raw, sheet_name=sheet, header=None, nrows=20)
        h = None
        for i, r in temp.iterrows():
            if any(k in r.astype(str).tolist() for k in map_dict.keys()): h = i; break
        
        if h is None: return pd.DataFrame(columns=cols_needed)
        
        df = pd.read_excel(file_raw, sheet_name=sheet, header=h)
        # Rename
        df.rename(columns=map_dict, inplace=True)
        
        # Add missing
        for c in cols_needed:
            if c not in df.columns: df[c] = None # or 0
            
        return df[cols_needed]
    except:
        return pd.DataFrame(columns=cols_needed)

# Fact_Quality
q_cols = ['ID_QC', 'ID_Batch', 'SKU_Produk', 'Total_Diperiksa', 'Jumlah_Lolos', 'Jumlah_Cacat', 'Jumlah_Rework', 'Jenis_Cacat']
q_map = {'SKU': 'SKU_Produk'} # Need more if avail
fact_quality = load_strict_fact('Quality', q_cols, q_map)
# Fill ID
fact_quality['ID_QC'] = range(1, len(fact_quality) + 1)
# Clean SKU
if 'SKU_Produk' in fact_quality.columns:
    fact_quality['SKU_Produk'] = fact_quality['SKU_Produk'].map(sku_map).fillna(fact_quality['SKU_Produk'])

# Fact_LeadTime
lt_cols = ['ID_Batch', 'SKU_Produk', 'Tanggal_PO_Masuk', 'Tanggal_Mulai_Jahit', 'Tanggal_Selesai_Jahit', 'Durasi_Menit', 'Status_Keterlambatan']
lt_map = {} # Raw headers unknown/status only
fact_leadtime = load_strict_fact('Leadtime atau Waktu PO (OUTFIT)', lt_cols, lt_map)
fact_leadtime['ID_Batch'] = range(1, len(fact_leadtime) + 1)

# Fact_Pengiriman
s_cols = ['ID_Pengiriman', 'No_Surat_Jalan', 'Tanggal_Kirim', 'Tanggal_Sampai', 'Status', 'SKU_Produk', 'Jumlah_Kirim']
s_map = {'Waktu Keberangkatan': 'Tanggal_Kirim', 'Waktu Tiba': 'Tanggal_Sampai'}
fact_ship = load_strict_fact('Pengiriman Barang', s_cols, s_map)
fact_ship['ID_Pengiriman'] = range(1, len(fact_ship) + 1)


# 6. Write
print(f"Writing {file_out} (Strict Schema)...")
with pd.ExcelWriter(file_out, engine='openpyxl') as writer:
    df_master.to_excel(writer, sheet_name='Dim_Produk', index=False)
    
    # Dim Penjahit
    dp = fact_produksi[['ID_Penjahit']].drop_duplicates().reset_index(drop=True)
    dp['Nama_Penjahit'] = dp['ID_Penjahit']
    dp.to_excel(writer, sheet_name='Dim_Penjahit', index=False)
    
    fact_produksi.to_excel(writer, sheet_name='Fact_Produksi', index=False)
    fact_biaya_final.to_excel(writer, sheet_name='Fact_Biaya', index=False)
    fact_prediksi.to_excel(writer, sheet_name='Fact_Prediksi_SDM', index=False)
    fact_quality.to_excel(writer, sheet_name='Fact_Quality', index=False)
    fact_leadtime.to_excel(writer, sheet_name='Fact_LeadTime', index=False)
    fact_ship.to_excel(writer, sheet_name='Fact_Pengiriman', index=False)

print("Done. Structure preserved.")
