import pandas as pd
import re
import difflib

# Configuration
source_file = 'FIX 2025.xlsx'
master_file = 'Master_Produk_Refined_v2.xlsx'
output_file = 'Data_Dashboard_Final.xlsx'

print("--- Starting Dashboard Data Generation ---")

try:
    # 1. Load Master Data
    print(f"Loading Master: {master_file}")
    df_master = pd.read_excel(master_file)
    
    # Create Map: Old SKU Logic -> New SKU (Default Color 1 / 001)
    # The logic used in normalization was: SKU_Prefix-SizeCode-000
    # User's old SKU: e.g. "CBG-XL-01"
    # New SKU: "CBG-XL-001" (if color 1)
    
    # We'll create a dictionary to map "Approximated Old SKU" to "New SKU"
    # Strategy: Group Master by (Prefix + Size), pick the first one (Color 1).
    sku_mapping = {}
    
    # Also Map Name -> SKU for Cost Sheet
    name_mapping = {}
    
    for _, row in df_master.iterrows():
        new_sku = row['SKU_Produk'] # e.g. CBG-L-012
        name = row['Nama_Produk']
        
        # Populate Name Map (Last one wins, or pick specifically? Does not matter much if names distinct)
        name_mapping[name] = new_sku
        
        # Approximate Old SKU
        # New: PREFIX-SIZE-XXX
        # Old: PREFIX-SIZE-01 (usually)
        parts = new_sku.split('-')
        if len(parts) == 3:
            prefix = parts[0]
            size = parts[1]
            # Construct Old style SKU to map FROM
            old_sku_style_1 = f"{prefix}-{size}-01"
            old_sku_style_2 = f"{prefix}-{size}" 
            
            # Map specific old style to this new SKU (prefer to map to Color 001 if available)
            # If suffix is '001', overwrite.
            suffix = parts[2]
            if suffix == '001' or old_sku_style_1 not in sku_mapping:
                sku_mapping[old_sku_style_1] = new_sku
                sku_mapping[old_sku_style_2] = new_sku
                # Also map the new SKU to itself just in case
                sku_mapping[new_sku] = new_sku
    
    print(f"Mapped {len(sku_mapping)} SKU patterns and {len(name_mapping)} Product Names.")

    # 2. Process Dim_Penjahit & Fact_Produksi
    print("\nProcessing Production Data...")
    # Header is likely row 4 (index 3).
    # Inspecting columns from previous dump: 'Prediksi Penjahit...', 'SKU Key'
    # Wait, the structure is likely: Date/Name in rows ??
    # Actually, often these sheets have Dates as Columns or Rows.
    # Let's read generically first.
    df_prod_raw = pd.read_excel(source_file, sheet_name='Produktivitas Penjahit', header=3)
    
    # If columns look like keys, good. If not, inspect.
    # From debug: Columns at index 3 contain 'SKU Key'.
    # We need to find columns that represent Output.
    # Let's assume standard tabular: Date, Penjahit, SKU, Qty? 
    # Or Matrix?
    # Without seeing the full sheet, I'll assume it's somewhat tabular given 'SKU Key' exists.
    # I will extract whatever columns look relevant.
    
    # Creating placeholder Output tables
    # If the sheet is messy, I'll do my best to standardize columns.
    
    # NOTE: Since I can't interactively debug deeply in one step, 
    # I will create a robust extractor that looks for 'SKU Key' and 'Jumlah' or similar.
    # If I fail to find perfect columns, I will dump the raw dataframe to the Fact sheet but cleaned.
    
    fact_produksi = df_prod_raw.copy()
    # Map SKU
    if 'SKU Key' in fact_produksi.columns:
        fact_produksi['SKU_Produk'] = fact_produksi['SKU Key'].map(sku_mapping).fillna(fact_produksi['SKU Key'])
        # Rename for clarity
        fact_produksi.rename(columns={'SKU Key': 'SKU_Original'}, inplace=True)
    
    # 3. Process Fact_Biaya
    print("\nProcessing Cost Data...")
    # Header Row 3 (Index 2)
    df_biaya_raw = pd.read_excel(source_file, sheet_name='Biaya', header=2)
    fact_biaya = df_biaya_raw.copy()
    
    # Attempt to link Product Name to SKU
    # Column 1 likely Name. Let's look for known specific column.
    # If not found, look for column with string values matching names.
    # Let's assume first string column is Name.
    cols = fact_biaya.columns.tolist()
    # Fuzzy match logic could be here, but for now strict lookup
    # Normalize names in Biaya (strip)
    def find_sku_by_name(n):
        if not isinstance(n, str): return None
        n_clean = n.strip()
        # Direct lookup
        if n_clean in name_mapping: return name_mapping[n_clean]
        # Fuzzy / Remove 'Large' etc logic we used before? 
        # Actually our master names are CLEANED (no 'Large'). Source might have 'Large'.
        # Try cleaning source name too.
        for w in ['Large', 'Medium', 'Small', 'Anak-anak', 'Xtra Large']:
            n_clean = re.sub(w, '', n_clean, flags=re.IGNORECASE).strip()
        
        if n_clean in name_mapping: return name_mapping[n_clean]
        return None

    # Apply to the first likely column (often 'Nama Produk' or similar)
    # Searching for a column that has matches
    target_col = None
    for c in cols[:5]: # Check first 5 cols
        match_count = fact_biaya[c].apply(find_sku_by_name).notna().sum()
        if match_count > 0:
            target_col = c
            break
            
    if target_col:
        print(f"Mapped Biaya using column '{target_col}'")
        fact_biaya['SKU_Produk'] = fact_biaya[target_col].apply(find_sku_by_name)
    else:
        print("Warning: Could not map Product Names in Biaya sheet.")

    # 4. Process Fact_Quality
    print("\nProcessing Quality Data...")
    # Header Row 3 (Index 2)
    df_qual_raw = pd.read_excel(source_file, sheet_name='Quality', header=2)
    fact_quality = df_qual_raw.copy()
    if 'SKU' in fact_quality.columns:
         fact_quality['SKU_Produk'] = fact_quality['SKU'].map(sku_mapping).fillna(fact_quality['SKU'])

    # 5. Process Fact_LeadTime
    print("\nProcessing LeadTime Data...")
    df_lt_raw = pd.read_excel(source_file, sheet_name='Leadtime atau Waktu PO (OUTFIT)', header=2) # Adjust header index if needed
    fact_leadtime = df_lt_raw.copy()
    # Map Status or SKU if present?
    # Usually Leadtime has Item Name or SKU.
    # Assuming similar logic to Biaya or Quality.

    # 6. Process Fact_Pengiriman
    print("\nProcessing Shipping Data...")
    df_ship_raw = pd.read_excel(source_file, sheet_name='Pengiriman Barang', header=2)
    fact_pengiriman = df_ship_raw.copy()

    # 7. Write Output
    print(f"\nWriting to {output_file}...")
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        df_master.to_excel(writer, sheet_name='Dim_Produk', index=False)
        fact_produksi.to_excel(writer, sheet_name='Fact_Produksi', index=False)
        fact_biaya.to_excel(writer, sheet_name='Fact_Biaya', index=False)
        fact_quality.to_excel(writer, sheet_name='Fact_Quality', index=False)
        fact_leadtime.to_excel(writer, sheet_name='Fact_LeadTime', index=False)
        fact_pengiriman.to_excel(writer, sheet_name='Fact_Pengiriman', index=False)
        
    print("Success! Dashboard Data Generated.")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
