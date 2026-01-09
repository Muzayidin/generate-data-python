import pandas as pd
import numpy as np
import random

# Files
file_in = 'Synthetic_Production_Data_All_Finished.xlsx'
file_out = 'Synthetic_Production_With_Quality.xlsx'

print(f"Generating Quality Data from {file_in}...")

# 1. Load Production Data
xls = pd.ExcelFile(file_in)
df_prod = pd.read_excel(xls, 'Fact_Produksi')

# 2. Simulate QC
qc_data = []
defect_types = [
    "Jahitan Lepas", 
    "Warna Tidak Rata", 
    "Noda Minyak", 
    "Ukuran Tidak Sesuai", 
    "Kancing Hilang", 
    "Sobek Kecil",
    "Pola Miring"
]

print("Simulating inspections...")
for idx, row in df_prod.iterrows():
    qty_prod = row['qty_dihasilkan']
    
    # Logic: 
    # 85% of batches are perfect.
    # 15% have some defects (1 to 5 units depending on batch size).
    
    is_perfect = random.random() < 0.85
    
    if is_perfect:
        qty_cacat = 0
        notes = "OK"
    else:
        # Defect Rate: 1% to 8% of the batch
        defect_rate = random.uniform(0.01, 0.08)
        qty_cacat = int(np.ceil(qty_prod * defect_rate))
        
        # Ensure at least 1 if defect exists
        qty_cacat = max(1, qty_cacat)
        # Ensure not more than total
        qty_cacat = min(qty_cacat, qty_prod)
        
        notes = random.choice(defect_types)
    
    qty_ok = qty_prod - qty_cacat
    
    qc_data.append({
        'tanggal': row['tanggal'],
        'produk_id': row['produk_id'],
        'qty_inspected': qty_prod,
        'qty_ok': qty_ok,
        'qty_cacat': qty_cacat,
        'notes': notes
    })

df_qc = pd.DataFrame(qc_data)

# 3. Save
print(f"Saving to {file_out}...")
with pd.ExcelWriter(file_out, engine='openpyxl') as writer:
    # Preserve original sheets
    for sheet in xls.sheet_names:
        df_old = pd.read_excel(xls, sheet)
        df_old.to_excel(writer, sheet_name=sheet, index=False)
    
    # Add Quality Sheet
    df_qc.to_excel(writer, sheet_name='Quality', index=False)

print(f"Done. Generated {len(df_qc)} QC records.")
