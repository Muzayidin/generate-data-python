import pandas as pd
import random
import numpy as np

# Files
file_in = 'Synthetic_Production_With_Quality.xlsx'
file_out = 'Synthetic_Production_Complete_v2.xlsx'

print(f"Generating Cost Data from {file_in}...")

# 1. Load Data
xls = pd.ExcelFile(file_in)
df_po = pd.read_excel(xls, 'Fact_PO')
df_prod = pd.read_excel(xls, 'Fact_Produksi')

print("Calculating costs...")

# 2. Pre-calculate Worker Counts per PO
# Group by PO to find unique workers
worker_counts = df_prod.groupby('po_id')['nama_penjahit'].nunique().reset_index()
worker_counts.rename(columns={'nama_penjahit': 'worker_count'}, inplace=True)

# 3. Generate Cost Data
# We only generate costs for Finished POs (which is all of them)
cost_data = []

for idx, row in df_po.iterrows():
    po_id = row['po_id']
    qty = row['qty_po']
    
    # Get worker count
    w_count = worker_counts.loc[worker_counts['po_id'] == po_id, 'worker_count'].values
    w_count = w_count[0] if len(w_count) > 0 else 1
    
    # Simulate Costs (in IDR approx)
    # Material: 50k - 150k per unit
    unit_mat_cost = random.randint(50000, 150000)
    total_material = unit_mat_cost * qty
    
    # Labor: ~100k per worker involved (simplified complexity) * days? 
    # Or just per unit? Let's do per unit labor cost ~20k-50k
    unit_labor_cost = random.randint(20000, 50000)
    total_labor = unit_labor_cost * qty
    
    # Overhead: 10% - 20% of prime cost
    prime_cost = total_material + total_labor
    overhead = int(prime_cost * random.uniform(0.10, 0.20))
    
    # Other: Small random fee
    other = random.randint(0, 50000)
    
    cost_data.append({
        'tanggal': row['tanggal_selesai'], # Cost applies on completion date
        'batch': po_id,
        'produk_id': row['produk_id'],
        'qty_produk': qty,
        'banyaknya_pekerja': w_count,
        'labor': total_labor,
        'material': total_material,
        'overhead': overhead,
        'other': other
    })

df_cost = pd.DataFrame(cost_data)

# 4. Save
print(f"Saving to {file_out}...")
with pd.ExcelWriter(file_out, engine='openpyxl') as writer:
    # Preserve all existing sheets
    for sheet in xls.sheet_names:
        df_old = pd.read_excel(xls, sheet)
        df_old.to_excel(writer, sheet_name=sheet, index=False)
    
    # Add Cost Sheet
    df_cost.to_excel(writer, sheet_name='biaya_produksi', index=False)

print(f"Done. Generated {len(df_cost)} cost records.")
