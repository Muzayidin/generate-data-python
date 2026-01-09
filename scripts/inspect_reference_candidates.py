import pandas as pd

files = ['FIX 2025.xlsx', 'Master_Produk_Full.xlsx', 'Master_Produk_Refined.xlsx']

for f in files:
    try:
        print(f"\n--- Checking {f} ---")
        xls = pd.ExcelFile(f)
        print("Sheets:", xls.sheet_names)
        
        # Determine likely relevant sheet
        sheet = xls.sheet_names[0]
        if 'Produk' in sheet:
            # Check headers
            df = pd.read_excel(f, sheet_name=sheet, nrows=5)
            print(f"Sample from {sheet}:")
            print(df.columns.tolist())
            print(df.head(2))
            
    except Exception as e:
        print(f"Error reading {f}: {e}")
