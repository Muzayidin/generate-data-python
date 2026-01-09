import pandas as pd

# Files
file_in = 'Synthetic_Production_Final_Costed.xlsx'
file_out = 'Final_OUTFIT_Data_2025.xlsx'
target_sheet = 'Leadtime atau Waktu PO (OUTFIT)'

print(f"Combining data into {file_out} (Sheet: {target_sheet})...")

# 1. Load Data
xls = pd.ExcelFile(file_in)
df_po = pd.read_excel(xls, 'Fact_PO')
df_penjahit = pd.read_excel(xls, 'Analisa_Penjahit')
df_produk = pd.read_excel(xls, 'Analisa_Produk')
df_produksi = pd.read_excel(xls, 'Fact_Produksi')
df_master = pd.read_excel(xls, 'Dim_Produk')
df_dim_penjahit = pd.read_excel(xls, 'Dim_Penjahit')
df_quality = pd.read_excel(xls, 'Quality')
df_biaya = pd.read_excel(xls, 'biaya_produksi')
df_hpp = pd.read_excel(xls, 'Dim_HPP_Estimasi')

# 2. Write to Excel
with pd.ExcelWriter(file_out, engine='openpyxl') as writer:
    # 2a. Create the Main Combined Sheet
    # Write PO first (A1)
    df_po.to_excel(writer, sheet_name=target_sheet, startrow=0, startcol=0, index=False)
    
    # Write Penjahit Analysis (Offset: Col 7 -> H1) 
    df_penjahit.to_excel(writer, sheet_name=target_sheet, startrow=0, startcol=7, index=False)
    
    # Write Product Analysis (Offset: Col 13 -> N1)
    df_produk.to_excel(writer, sheet_name=target_sheet, startrow=0, startcol=13, index=False)
    
    # 2b. Write other sheets
    df_produksi.to_excel(writer, sheet_name='Fact_Produksi', index=False)
    df_master.to_excel(writer, sheet_name='Dim_Produk', index=False)
    df_dim_penjahit.to_excel(writer, sheet_name='Dim_Penjahit', index=False)
    df_quality.to_excel(writer, sheet_name='Quality', index=False)
    df_biaya.to_excel(writer, sheet_name='biaya_produksi', index=False)
    df_hpp.to_excel(writer, sheet_name='Dim_HPP_Estimasi', index=False)

print("Done. Layout created.")
