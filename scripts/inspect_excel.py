import pandas as pd
import os

file_path = "FIX 2025.xlsx"

if not os.path.exists(file_path):
    print(f"File not found: {file_path}")
    exit()

try:
    xls = pd.ExcelFile(file_path)
    print(f"Sheet names: {xls.sheet_names}")
    for sheet_name in xls.sheet_names:
        print(f"\n--- Sheet: {sheet_name} ---")
        try:
            df_preview = pd.read_excel(file_path, sheet_name=sheet_name, nrows=5)
            print(df_preview.to_string())
            # Get dimensions without reading everything if possible, or just read headers
            # To get row count efficiently we might need to read it, but for 1.6MB it's fine.
            df_full = pd.read_excel(file_path, sheet_name=sheet_name)
            print(f"\nShape: {df_full.shape}")
            print(f"Columns: {df_full.columns.tolist()}")
        except Exception as e:
            print(f"Error reading sheet {sheet_name}: {e}")
except Exception as e:
    print(f"Error opening excel file: {e}")
