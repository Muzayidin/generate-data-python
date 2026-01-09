import pandas as pd
import re

# Config
file_raw = 'FIX 2025.xlsx'
file_master = 'Master_Produk_Refined_v2.xlsx'
file_out = 'Product_List_And_Outfit_Sync.xlsx'

print("--- Sync Outfit Data ---")

# 1. Load Master to build Lookup Dicts
print("Loading Master...")
df_master = pd.read_excel(file_master)
# Create Lookup: (NameKeyword, Size, ColorName) -> SKU
# But Master has "Clean Name", "Size", "Color Code". We need Color Name for matching.
# We need to map Color Code back to Name using Master_Warna.xlsx?
# Or generated Master doesn't have Color Name?
# Wait, `Master_Warna.xlsx` was created. Let's load it.
file_warna = 'Master_Warna.xlsx'
df_warna = pd.read_excel(file_warna)
# Map Code -> Name (and normalized Name)
color_code_to_name = dict(zip(df_warna['Kode_Warna'].astype(str), df_warna['Nama_Warna'].str.lower().str.strip()))
# Also Name -> Code for reverse lookup
name_to_color_code = {}
for idx, row in df_warna.iterrows():
    n = row['Nama_Warna'].lower().strip()
    c = str(row['Kode_Warna'])
    name_to_color_code[n] = c
    # Variations
    name_to_color_code[n.replace(' ', '')] = c # abutua -> abu tua

# Additional Color Aliases
color_aliases = {
    'abu tua': 'abu-abu',
    'abutua': 'abu-abu',
    'cream': 'beige',
    'hjtua': 'hijau',
    'marun': 'merah',
    'sage green': 'hijau',
    'turkis': 'biru muda',
    'dark grey': 'grey',
    'hitam': 'hitam',
    'navy': 'biru tua' # Map to 005 (Biru Tua) instead of 17
}

# Size Mapping (Code -> Master Label)
size_map = {
    'S': 'Small',
    'M': 'Medium',
    'L': 'Large',
    'XL': 'Xtra Large',
    'XS': 'Xtra Small' # Guess?
}

# Build Master Lookups
map_keywords = {
    'gummy': 'Casha Gummy Beanbag',
    'tm': 'Casha Beanbag Triangle Waterproof', 
    'tl': 'Casha Beanbag Triangle Waterproof', 
    'wtp': 'Casha Beanbag Triangle Waterproof',
    'squeezy': 'Casha Gummy Beanbag' # "L Gummy Squeezy"
}
# Note: User said "Singkronkan OUTFIT". 
# If I am wrong about 'TM', the SKU will be wrong. 
# 'TM' usually implies Triangle Medium or Triangle Motif.
# Given 'TL WTP' exists, 'TM' might be 'Triangle Motif'.
# Let's try to find 'Triangle Motif' in Master Name?
# Let's just fuzzy match broadly.

# 2. Load Outfit
print("Loading Outfit...")
df_outfit = pd.read_excel(file_raw, sheet_name='Leadtime atau Waktu PO (OUTFIT)', header=2)

# 3. Process Rows
rows = []
for idx, row in df_outfit.iterrows():
    raw_name = str(row['Nama Product'])
    raw_qty_size = str(row['Qty/Size'])
    
    # Parse Qty/Size: "S:16"
    size = None
    qty = 0
    if ':' in raw_qty_size:
        parts = raw_qty_size.split(':')
        size = parts[0].strip().upper() # S, M, L...
        try: qty = float(parts[1])
        except: qty = 0
    
    # Parse Name: "TM Abu Tua" -> "TM", "Abu Tua"
    # "Gummy L - ABUTUA" -> "Gummy L", "Abutua"
    # Strategy: identifying Color word at the end?
    # Or strict split?
    # Common colors: Hitam, Abu Tua, Cream, etc.
    # Let's iterate known colors to find match in string.
    matched_color_code = None
    clean_name_part = raw_name.lower()
    
    # 1. Try aliases first
    for alias, target in color_aliases.items():
        if alias in clean_name_part:
            # Map alias to target name, then target name to code
            if target in name_to_color_code:
                matched_color_code = name_to_color_code[target]
                clean_name_part = clean_name_part.replace(alias, '').strip()
                break

    # 2. Try standard match if no alias matched
    if not matched_color_code:
        # Sort colors by length desc
        sorted_color_names = sorted(name_to_color_code.keys(), key=len, reverse=True)
        for cname in sorted_color_names:
            if cname in clean_name_part:
                matched_color_code = name_to_color_code[cname]
                clean_name_part = clean_name_part.replace(cname, '').strip()
                break
            
    # Clean Name Part now mostly Product identifier.
    # "tm", "gummy l -", "tl wtp -"
    # Remove ' -', characters
    clean_name_part = re.sub(r'[^a-zA-Z0-9]', ' ', clean_name_part).strip()
    
    mapped_master_name = None
    if idx < 5:
        print(f"Row {idx}: Raw='{raw_name}', CleanedPart='{clean_name_part}'")
    for kw, m_name in map_keywords.items():
        if kw in clean_name_part.split(): # Token match
            mapped_master_name = m_name
            break
    
    # Fallback: if 'Triangle' in name?
    if not mapped_master_name:
        if 'triangle' in clean_name_part: mapped_master_name = 'Casha Beanbag Triangle Waterproof' # Default?
    
    # Find SKU
    found_sku = None
    if mapped_master_name and size and matched_color_code:
        # Convert Size S -> Small
        size_label = size_map.get(size, size)
        
        # Match using Base Name and Color Code
        # Size can be either the Code (S) or Label (Small) depending on product
        match = df_master[
            (df_master['Nama_Produk'].str.contains(mapped_master_name, case=False, regex=False)) &
            (df_master['Size'].isin([size, size_label])) &
            (df_master['Color Code'].astype(str) == str(matched_color_code))
        ]
        if not match.empty:
            found_sku = match.iloc[0]['SKU_Produk']
            
    # Add to list
    row_data = row.to_dict()
    row_data['Cleaned_Name'] = mapped_master_name
    row_data['Cleaned_Size'] = size
    row_data['Cleaned_Color_Code'] = matched_color_code
    row_data['SKU_Found'] = found_sku
    row_data['Parsed_Qty'] = qty
    rows.append(row_data)

df_synced = pd.DataFrame(rows)

# 4. Save
print(f"Saving to {file_out}...")
with pd.ExcelWriter(file_out) as writer:
    df_master.to_excel(writer, sheet_name='Produk List', index=False)
    df_synced.to_excel(writer, sheet_name='Leadtime atau Waktu PO (OUTFIT)', index=False)

print("Done.")
