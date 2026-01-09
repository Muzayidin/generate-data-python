import pandas as pd
import os

ref_file = 'd:/DATA SAINS/projek salman/data pre/Product List.xlsx'

print(f"Inspecting {ref_file}...")
if not os.path.exists(ref_file):
    print("File not found!")
else:
    try:
        xl = pd.ExcelFile(ref_file)
        print("Sheet names:", xl.sheet_names)
        for sheet in xl.sheet_names:
            print(f"\n--- Sheet: {sheet} ---")
            df = pd.read_excel(ref_file, sheet_name=sheet, nrows=5)
            print("Columns:", list(df.columns))
            print(df.head())
    except Exception as e:
        print(f"Error: {e}")
