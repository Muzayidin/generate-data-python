import pandas as pd
import itertools

source_file = 'FIX 2025.xlsx'
output_file = 'Master_Produk_Full.xlsx'

print(f"Reading {source_file}...")
try:
    # Header is at row index 3 (4th row)
    df = pd.read_excel(source_file, sheet_name='Produk List', header=3)
    
    # Select relevant columns (Column names are Product, SKU, Size, Color)
    # Note: If there are leading empty columns, pandas might not have named them properly or we need to filter.
    # Looking at previous debug, the column names should be valid strings 'Product', 'SKU', etc.
    
    # Filter only rows where Product is not NaN
    df = df.dropna(subset=['Product'])
    
    normalized_rows = []
    
    for index, row in df.iterrows():
        product_name = row['Product']
        sku_base = row['SKU']
        sizes_raw = str(row['Size']) if pd.notna(row['Size']) else ""
        colors_raw = str(row['Color']) if pd.notna(row['Color']) else ""
        
        # Split by comma and strip whitespace
        sizes = [s.strip() for s in sizes_raw.split(',') if s.strip()]
        colors = [c.strip() for c in colors_raw.split(',') if c.strip()]
        
        # Handle cases where Size or Color might be empty
        if not sizes:
            sizes = ["All Size"]
        if not colors:
            colors = ["Default"]
            
        # Cartesian product
        for size, color in itertools.product(sizes, colors):
            # Create a specific SKU if desired, otherwise use Base SKU
            # For now, we'll keep SKU Base. A real system might append -S-BLK etc.
            
            normalized_rows.append({
                'Nama_Produk': product_name,
                'SKU_Base': sku_base,
                'Size': size,
                'Color': color,
                'Variant_SKU': f"{sku_base}-{size}-{color}" # Generate a unique ID hint
            })
            
    result_df = pd.DataFrame(normalized_rows)
    
    # Reorder columns to match the "Master Produk" schema we designed earlier roughly
    # Schema: SKU_Produk, Nama_Produk, Kategori_Produk ...
    # We will map Variant_SKU to SKU_Produk
    
    final_df = result_df[['Variant_SKU', 'Nama_Produk', 'Size', 'Color', 'SKU_Base']]
    final_df.columns = ['SKU_Produk', 'Nama_Produk', 'Size', 'Color', 'Kategori_Produk_Hint'] 
    # Using SKU Base as Kategori hint for now
    
    final_df.to_excel(output_file, index=False)
    print(f"Successfully created {output_file} with {len(final_df)} variants.")
    print("Sample rows:")
    print(final_df.head())

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
