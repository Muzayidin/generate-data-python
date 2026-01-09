import pandas as pd
import random

# Files
file_in = 'Synthetic_Production_Complete_v2.xlsx'
file_out = 'Synthetic_Production_With_HPP.xlsx'

print(f"Generating HPP Data from {file_in}...")

# 1. Load Product Data
xls = pd.ExcelFile(file_in)
df_master = pd.read_excel(xls, 'Dim_Produk')

hpp_data = []

# Cost Parameters (Estimates in IDR)
# Fabric Prices (per meter or kg)
PRICE_POLY_CANVAS = 35000  # Beanbag Outer
PRICE_POLY_STYRENE = 25000 # Beads per kg
PRICE_COTTON_COMBED = 65000 # Kids Wear (per kg ~ 3 meters) -> ~22k/m
PRICE_TR_COTTON = 28000     # Scrubs (Oxford/Drill)
HOURLY_WAGE = 18000         # Entry level garment worker (approx)

print("Calculating HPP for each SKU...")

for idx, row in df_master.iterrows():
    sku = row['SKU_Produk'] # Corrected from produk_id
    name = row['Nama_Produk']
    
    # Defaults
    category = "General"
    mat_yield = 1.0
    mat_price = 20000
    acc_cost = 2000 # Thread, label
    smv = 30 # Standard Minute Value (Labor time)
    
    # Logic by Name
    name_lower = name.lower()
    
    # 1. BEANBAGS
    if 'beanbag' in name_lower:
        category = "Beanbag"
        # Size based logic
        if 'large' in name_lower or 'xtra' in name_lower:
            mat_yield = 4.5 # meters
            filler_kg = 3.5
        elif 'medium' in name_lower:
            mat_yield = 3.5
            filler_kg = 2.5
        else: # Small/Triangle
            mat_yield = 2.5
            filler_kg = 1.5
            
        mat_price = PRICE_POLY_CANVAS
        
        # Beanbag specific: Filler Cost
        filler_cost = filler_kg * PRICE_POLY_STYRENE
        acc_cost = 5000 # Zipper heavy duty
        smv = 45 # Cut, Sew, Fill
        
        material_base = (mat_yield * mat_price) + filler_cost
        
    # 2. MEDICAL SCRUBS
    elif 'scrub' in name_lower:
        category = "Medical Scrub"
        mat_price = PRICE_TR_COTTON
        acc_cost = 3000 # Elastic, Drawstring
        
        if 'setelan' in name_lower:
            mat_yield = 2.8 # Top + Bottom
            smv = 60
        elif 'top' in name_lower or 'atasan' in name_lower:
            mat_yield = 1.5
            smv = 35
        elif 'bottom' in name_lower or 'celana' in name_lower:
            mat_yield = 1.3
            smv = 30
        else:
            mat_yield = 2.0
            smv = 45
            
        material_base = mat_yield * mat_price
        
    # 3. KIDS WEAR
    elif 'anak' in name_lower or 'kaos' in name_lower or 'dress' in name_lower:
        category = "Kids Wear"
        mat_price = 25000 # Cotton/Rayon per meter
        acc_cost = 1500 # Buttons
        
        if 'setelan' in name_lower:
            mat_yield = 1.2
            smv = 40
        elif 'dress' in name_lower:
            mat_yield = 1.5
            smv = 45
        else:
            mat_yield = 0.8
            smv = 25
            
        material_base = mat_yield * mat_price
        
    else:
        # Fallback
        material_base = 50000
        smv = 30
        
    # Calculate Component Costs
    labor_cost = (smv / 60) * HOURLY_WAGE
    overhead = (material_base + labor_cost + acc_cost) * 0.15 # 15% Overhead
    
    total_hpp = material_base + acc_cost + labor_cost + overhead
    
    hpp_data.append({
        'produk_id': sku,
        'Nama_Produk': name,
        'Kategori': category,
        'Estimasi_Yield_Mat': mat_yield,
        'Harga_Mat_Per_Unit': mat_price,
        'Biaya_Bahan_Baku': material_base,
        'Biaya_Aksesoris': acc_cost,
        'Estimasi_Waktu_Jahit_Menit': smv,
        'Biaya_Tenaga_Kerja': labor_cost,
        'Overhead_Pabrik': overhead,
        'HPP_Total': total_hpp
    })

df_hpp = pd.DataFrame(hpp_data)

# 4. Save
print(f"Saving to {file_out}...")
with pd.ExcelWriter(file_out, engine='openpyxl') as writer:
    # Preserve original sheets
    for sheet in xls.sheet_names:
        df_old = pd.read_excel(xls, sheet)
        df_old.to_excel(writer, sheet_name=sheet, index=False)
    
    # Add HPP Sheet
    df_hpp.to_excel(writer, sheet_name='Dim_HPP_Estimasi', index=False)

print(f"Done. Generated HPP data for {len(df_hpp)} products.")
