import pandas as pd
f = 'Data_Dashboard_Final.xlsx'
print(f"Inspecting {f}...")

df_biaya = pd.read_excel(f, sheet_name='Fact_Biaya')
print("\n--- Fact_Biaya Sample ---")
print(df_biaya[['Tanggal', 'Total_Pekerja_Harian', 'Jumlah']].head(10))

# Check uniqueness of worker count per date
print("\n--- Worker Count Consistency ---")
stats = df_biaya.groupby('Tanggal')['Total_Pekerja_Harian'].unique()
print(stats.head())

df_prod = pd.read_excel(f, sheet_name='Fact_Produksi')
print("\n--- Fact_Produksi Prediksi ---")
print(df_prod[['SKU_Produk', 'Jumlah', 'Prediksi_Penjahit_100pcs']].head())
