import pandas as pd

source_file = 'FIX 2025.xlsx'
print(f"Reading {source_file}...")
try:
    df = pd.read_excel(source_file, sheet_name='Produk List', header=3)
    df = df.dropna(subset=['Product'])
    
    unique_colors = set()
    unique_sizes = set()
    
    for index, row in df.iterrows():
        sizes_raw = str(row['Size']) if pd.notna(row['Size']) else ""
        colors_raw = str(row['Color']) if pd.notna(row['Color']) else ""
        
        for s in sizes_raw.split(','):
            if s.strip(): unique_sizes.add(s.strip())
            
        for c in colors_raw.split(','):
            if c.strip(): unique_colors.add(c.strip())
            
    print("\n--- Unique Colors ---")
    for c in sorted(list(unique_colors)):
        print(c)
        
    print("\n--- Unique Sizes ---")
    for s in sorted(list(unique_sizes)):
        print(s)

except Exception as e:
    print(f"Error: {e}")
