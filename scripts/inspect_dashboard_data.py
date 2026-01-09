import pandas as pd

f = 'Data_Dashboard_Final.xlsx'
print(f"Inspecting {f}...")

xls = pd.ExcelFile(f)
print(f"Sheets: {xls.sheet_names}")

for s in xls.sheet_names:
    df = pd.read_excel(f, sheet_name=s)
    print(f"\n--- {s} ---")
    print(f"Rows: {len(df)}")
    if len(df) > 0:
        print("Columns:", df.columns.tolist())
        # Check SKU validity if applicable
        if 'SKU_Produk' in df.columns:
            non_null_sku = df['SKU_Produk'].notna().sum()
            print(f"Valid SKU Count: {non_null_sku} / {len(df)}")
            print(df[['SKU_Produk']].head())
            
        if s == 'Fact_Biaya':
             print(df.head(2))
