import pandas as pd
file_master = 'Master_Produk_Refined_v2.xlsx'
df = pd.read_excel(file_master)

print("--- Debug Match Row 1 ---")
# Query params
base = 'Casha Beanbag Triangle Waterproof'
size = 'Small'
code = '12'

print(f"Searching for: Base='{base}', Size='{size}', Code='{code}'")

# Check Base
match_base = df[df['Nama_Produk'].str.contains(base, case=False)]
print(f"Match Base Count: {len(match_base)}")

if len(match_base) > 0:
    # Check Size
    match_size = match_base[match_base['Size'] == size]
    print(f"Match Size Count: {len(match_size)}")
    
    if len(match_size) > 0:
        # Check Color
        print("Sample Colors in Match Size:")
        print(match_size[['Color Code', 'SKU_Produk']].head())
        
        match_final = match_size[match_size['Color Code'].astype(str) == code]
        print(f"Match Final Count: {len(match_final)}")
        if not match_final.empty:
            print("Found SKU:", match_final.iloc[0]['SKU_Produk'])
    else:
        print("Available Sizes in Base:", match_base['Size'].unique())
