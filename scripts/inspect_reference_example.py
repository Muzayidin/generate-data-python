import pandas as pd

ref_file = r'd:\DATA SAINS\projek salman\data pre\Product List.xlsx'

print(f"Inspecting {ref_file}...")
try:
    df = pd.read_excel(ref_file)
    print("Columns:", df.columns.tolist())
    print("\n--- Sample Rows ---")
    print(df.head())
    
    # Check SKU format in sample
    if 'SKU' in df.columns:
        print("\n--- SKU Sample ---")
        print(df['SKU'].head().tolist())
    elif 'SKU_Produk' in df.columns:
         print("\n--- SKU Sample ---")
         print(df['SKU_Produk'].head().tolist())
         
except Exception as e:
    print(f"Error: {e}")
