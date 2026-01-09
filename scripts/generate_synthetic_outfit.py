import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# Files
file_master = 'Master_Produk_Refined_v2.xlsx'
file_out = 'New_Outfit_Data_Fixed.xlsx'

print("--- Generating Synthetic OUTFIT Data ---")

# 1. Load Master to get valid IDs
print("Loading Master SKUs...")
df_master = pd.read_excel(file_master)
valid_skus = df_master['SKU_Produk'].unique().tolist()

# 2. Generate 20 Workers
print("Generating 20 Workers...")
names = [
    "Budi", "Siti", "Agus", "Wati", "Joko", "Sri", "Iwan", "Ani", 
    "Rudi", "Dewi", "Santoso", "Lestari", "Eko", "Yanti", "Adi", 
    "Rina", "Bambang", "Nur", "Hendra", "Indah"
]
# Ensure exactly 20
while len(names) < 20:
    names.append(f"Pekerja_{len(names)+1}")
workers = [{"ID_Penjahit": f"P{i+1:03d}", "Nama_Penjahit": n} for i, n in enumerate(names[:20])]
df_workers = pd.DataFrame(workers)

# 3. Generate PO Data (Jan - Sep 2025)
print("Generating POs (Jan 1 - Sep 30 2025)...")
start_date = datetime(2025, 1, 1)
end_date = datetime(2025, 9, 30)
days = (end_date - start_date).days + 1

po_data = []
po_counter = 1

for d in range(days):
    current_date = start_date + timedelta(days=d)
    # Random number of POs per day (e.g., 5 to 15)
    num_orders = random.randint(5, 15)
    
    for _ in range(num_orders):
        po_id = f"PO-2025-{po_counter:04d}"
        sku = random.choice(valid_skus)
        # Update Min to 30 to satisfy "Min 30 Production/Day" constraint
        qty = random.choice([30, 40, 50, 60, 80]) 
        
        po_data.append({
            "po_id": po_id,
            "produk_id": sku,
            "tanggal_mulai": current_date.date(), # Date only
            "tanggal_selesai": None, 
            "qty_po": qty
        })
        po_counter += 1

df_outfit = pd.DataFrame(po_data)

# 4. Save
print(f"Saving to {file_out}...")
with pd.ExcelWriter(file_out, engine='openpyxl') as writer:
    df_master.to_excel(writer, sheet_name='Produk List', index=False)
    df_outfit.to_excel(writer, sheet_name='OUTFIT', index=False)
    df_workers.to_excel(writer, sheet_name='Dim_Penjahit', index=False)

print(f"Done. Generated {len(df_outfit)} POs and {len(df_workers)} Workers.")
