import pandas as pd

df = pd.read_excel('Master_Produk_Refined_v2.xlsx')
print(df[['SKU_Produk', 'Nama_Produk', 'Size']].head(20))

print("\n--- Rows with Xtra Large ---")
print(df[df['Size'] == 'XL'][['Nama_Produk']].head())
