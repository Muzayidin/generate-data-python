import pandas as pd

output_file = 'Master_Produk_Refined_v2.xlsx'
print(f"Inspecting {output_file}...")

try:
    df = pd.read_excel(output_file)
    print("Columns:", df.columns.tolist())
    print(f"Total Rows: {len(df)}")
    
    print("\n--- Sample Rows ---")
    print(df.head(10))
    
    # Check Columns for strict compliance
    expected_cols = ['SKU_Produk', 'Nama_Produk', 'Size', 'Color Code', 'keterangan']
    missing = [c for c in expected_cols if c not in df.columns]
    if missing:
        print(f"MISSING COLUMNS: {missing}")
    
    print("\n--- Unique Color Codes (Should be integers/strings 1..N) ---")
    print(df['Color Code'].unique())
    
    print("\n--- Unique Sizes ---")
    print(df['Size'].unique())
    
    # Check for Keterangan
    print("\n--- Rows with Keterangan (Sample) ---")
    print(df[['Size', 'keterangan']].sample(5))

    # Check for SKU format
    print("\n--- SKU Sample ---")
    print(df['SKU_Produk'].sample(10).tolist())

except Exception as e:
    print(e)
