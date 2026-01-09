import pandas as pd
f = 'Product_List_And_Outfit_Sync.xlsx'
print(f"Inspecting {f}...")
df = pd.read_excel(f, sheet_name='Leadtime atau Waktu PO (OUTFIT)')
total = len(df)
found = df['SKU_Found'].notna().sum()
print(f"SKU Match Rate: {found}/{total} ({found/total*100:.1f}%)")
print(df[['Nama Product', 'Cleaned_Name', 'Cleaned_Size', 'Cleaned_Color_Code', 'SKU_Found']].head(10))
