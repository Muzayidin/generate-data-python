import pandas as pd
import sys

file_path = "FIX 2025.xlsx"

try:
    print(f"Reading {file_path}...")
    xls = pd.ExcelFile(file_path)
    
    # Read all sheets with header=3
    sheets = {}
    for name in xls.sheet_names:
        try:
            # header=3 means the 4th row (index 3) is the header
            df = pd.read_excel(file_path, sheet_name=name, header=3)
            # Drop purely empty columns/rows
            df = df.dropna(how='all', axis=1).dropna(how='all', axis=0)
            
            sheets[name] = df
            print(f"\n[SHEET: {name}]")
            print(f" - Shape: {df.shape}")
            print(f" - Columns: {list(df.columns)}")
        except Exception as e:
            print(f"Error reading {name}: {e}")

    # Analyze Consistency
    print("\n--- CONSISTENCY CHECK ---")
    
    # Identify Master Sheet (Produk List)
    master_sheet_name = next((n for n in sheets if 'produk' in n.lower()), None)
    
    if master_sheet_name:
        master_df = sheets[master_sheet_name]
        print(f"Using '{master_sheet_name}' as Master.")
        
        # Find SKU column
        master_sku_col = next((c for c in master_df.columns if isinstance(c, str) and ('sku' in c.lower() or 'kode' in c.lower())), None)
        
        if master_sku_col:
            print(f"Detected Master SKU column: '{master_sku_col}'")
            # Clean Master IDs
            master_ids = master_df[master_sku_col].dropna().astype(str).str.strip()
            unique_master = set(master_ids)
            print(f"Total Rows: {len(master_ids)}")
            print(f"Unique Master SKUs: {len(unique_master)}")
            
            # Check for duplicates in Master
            if len(master_ids) != len(unique_master):
                print(f"WARNING: Duplicates found in Master '{master_sku_col}'!")
                print(master_ids[master_ids.duplicated()].tolist())

            for name, df in sheets.items():
                if name == master_sheet_name: continue
                if name == 'Notes': continue # Skip notes
                
                # Find SKU column in other sheets
                sheet_sku_col = next((c for c in df.columns if isinstance(c, str) and ('sku' in c.lower() or 'kode' in c.lower())), None)
                
                if sheet_sku_col:
                    sheet_ids = df[sheet_sku_col].dropna().astype(str).str.strip()
                    unique_sheet = set(sheet_ids)
                    
                    missing_in_master = unique_sheet - unique_master
                    missing_in_sheet = unique_master - unique_sheet
                    
                    print(f"\nSheet '{name}':")
                    print(f" - SKU Column: '{sheet_sku_col}'")
                    print(f" - Unique SKUs: {len(unique_sheet)}")
                    
                    if missing_in_master:
                        print(f" - CRITICAL: {len(missing_in_master)} SKUs in this sheet are NOT in Master!")
                        print(f"   -> {list(missing_in_master)[:5]}")
                    
                    if missing_in_sheet:
                        print(f" - Info: {len(missing_in_sheet)} Master SKUs missing from this sheet.")
                else:
                    print(f"\nSheet '{name}': No SKU column found.")
        else:
            print(f"Could not find SKU column in '{master_sheet_name}'. Columns: {list(master_df.columns)}")
    else:
        print("Could not find 'Produk List' sheet.")

except Exception as e:
    print(f"Detailed Error: {e}")
