import pandas as pd
import itertools
import re

source_file = 'FIX 2025.xlsx'
output_color_file = 'Master_Warna.xlsx'
output_product_file = 'Master_Produk_Refined_v2.xlsx'

# 1. Define Standard Mappings
# 1. Define Standard Mappings
# Size Mapping based on user request "Large->L", "Small->S", etc.
size_mapping_code = {
    'Small': 'S',
    'Medium': 'M',
    'Large': 'L',
    'Xtra Large': 'XL',
    'Anak-anak': 'K'
}

# Words to remove from Product Name to make it generic
# Sorted by length descending to remove "Xtra Large" before "Large"
words_to_remove = ['Xtra Large', 'Large', 'Medium', 'Small', 'Anak-anak']

# 2. Extract Data
print(f"Reading {source_file}...")
try:
    df = pd.read_excel(source_file, sheet_name='Produk List', header=3)
    df = df.dropna(subset=['Product'])
    
    # Collect all unique colors to assign codes
    all_colors = set()
    
    def clean_color_name(c_name):
        c = c_name.strip()
        if c == "Garis-garis)": return "Garis-garis"
        if c == "Pola Klasik (Bunga": return "Pola Klasik"
        return c

    for raw_c in df['Color'].dropna().astype(str):
        for c in raw_c.split(','):
            c_clean = clean_color_name(c)
            if c_clean: all_colors.add(c_clean)
            
    # Assign Codes to Colors (1, 2, 3...) -> but string "1", "2"
    sorted_colors = sorted(list(all_colors))
    color_map = {}
    color_rows = []
    
    for i, color in enumerate(sorted_colors):
        # Code logic: just integer 1, 2, 3
        code_int = i + 1
        color_map[color] = str(code_int)
        color_rows.append({'Kode_Warna': code_int, 'Nama_Warna': color})
        
    # Save Master Warna
    pd.DataFrame(color_rows).to_excel(output_color_file, index=False)
    print(f"Created {output_color_file} with {len(color_rows)} colors.")
    
    # 3. Process Products
    normalized_rows = []
    
    # Reverse map for labels: S -> Small, K -> Anak-anak, etc.
    # We want to reconstruct the full name: "Casha ... Xtra Large"
    code_to_label = {v: k for k, v in size_mapping_code.items()}
    
    # Helper to clean product name
    def clean_product_name(name):
        cleaned = name
        for w in words_to_remove:
            pattern = re.compile(re.escape(w), re.IGNORECASE)
            cleaned = pattern.sub("", cleaned)
        return cleaned.strip()
    
    for index, row in df.iterrows():
        original_product_name = row['Product']
        base_product_name = clean_product_name(original_product_name)
        
        sku_raw = str(row['SKU']).strip() 
        sizes_raw = str(row['Size']) if pd.notna(row['Size']) else ""
        colors_raw = str(row['Color']) if pd.notna(row['Color']) else ""

        sizes = [s.strip() for s in sizes_raw.split(',') if s.strip()]
        colors = [c.strip() for c in colors_raw.split(',') if c.strip()]
        
        if not sizes: sizes = ["All Size"]
        if not colors: colors = ["Default"]
        
        # Determine Base SKU
        # Constraint: SKU inputs are like "CBG-XL-01" or "SS-L-03"
        # We need to strip the last part (color code placeholder) and possibly the size part if we want to reconstruct it beautifully
        # BUT, the user example SKU_Produk is "CGB-L-001".
        # Input SKU: "CBG-XL-01".
        # If we take "CBG-XL-01" split by '-', we get ['CBG', 'XL', '01'].
        # Base likely 'CBG'.
        
        parts = sku_raw.split('-')
        if len(parts) >= 3:
            # Assumes format PREFIX-SIZE-SUFFIX
            sku_prefix = parts[0]
        elif len(parts) == 2:
             # Maybe PREFIX-SUFFIX
             sku_prefix = parts[0]
        else:
            sku_prefix = sku_raw

        for size_str, color_str in itertools.product(sizes, colors):
            final_color_name = clean_color_name(color_str)
            if not final_color_name: continue
            
            # Color Code: "1", "2"...
            color_code_simple = color_map.get(final_color_name, "0")
            
            # Formatted Color Code for SKU: "001", "002"
            try:
                sku_color_suffix = f"{int(color_code_simple):03d}"
            except:
                sku_color_suffix = "000"
            
            # Handle Size
            # Example: "XS (6-12 bulan)"
            # Size Code: XS
            # Keterangan: 6-12 bulan
            
            # Example: "Large"
            # Size Code: L
            # Keterangan: Large
            
            size_code = size_str
            keterangan_val = size_str # Default keterangan is the full string or simplified
            
            match = re.search(r'(.*?)\s*(\(.*?\))', size_str)
            if match:
                size_part = match.group(1).strip()
                ket_part = match.group(2).strip().replace('(','').replace(')','') # Strip parens for cleaner text? Or keep them?
                # Example showed "6-12 bulan" without parens in column 'keterangan' for "Dress Anak"
                # Ref file: "DA-XS-003", Size "XS", keterangan "6-12 bulan"
                
                size_code = size_part
                keterangan_val = ket_part
            else:
                 # No parens.
                 # If it is "Large", mapping to "L".
                 # Keterangan becomes "Large".
                 if size_str in size_mapping_code:
                     size_code = size_mapping_code[size_str]
                     keterangan_val = size_str
                 else:
                     # e.g. "S", "M", "L" already
                     # If input is "L", mapped to "L". Keterangan "L".
                     pass

            # Finalize Size Code for SKU
            # Ensure standard mapping is applied to size_code if not done
            if size_code in size_mapping_code:
                size_code = size_mapping_code[size_code]
            
            # Construct New SKU
            # Format: PREFIX - SIZE_CODE - 3DIGIT_COLOR
            new_sku = f"{sku_prefix}-{size_code}-{sku_color_suffix}"
            
            # Construct Final Product Name
            # "Casha ... " + "Xtra Large"
            # If size_code in map (S, M, L, XL, K), use the full label.
            # Else use size_code itself or part of it?
            
            size_label_for_name = code_to_label.get(size_code, size_code)
            
            # If label is already in base name (unlikely after cleaning), skip
            # But we cleaned it.
            
            # Formatting: "Name Size"
            if size_label_for_name:
                 final_product_name = f"{base_product_name} {size_label_for_name}"
            else:
                 final_product_name = base_product_name
            
            normalized_rows.append({
                'SKU_Produk': new_sku,
                'Nama_Produk': final_product_name,
                'Size': size_code,
                'Color Code': color_code_simple, # The single digit/integer string
                'keterangan': keterangan_val
            })

    final_df = pd.DataFrame(normalized_rows)
    
    # Enforce column order: SKU_Produk, Nama_Produk, Size, Color Code, keterangan
    cols = ['SKU_Produk', 'Nama_Produk', 'Size', 'Color Code', 'keterangan']
    final_df = final_df[cols]
    
    final_df.to_excel(output_product_file, index=False)
    print(f"Created {output_product_file} with {len(final_df)} variants.")
    print("Sample:\n", final_df.head())

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
