import pandas as pd

target_file = 'FIX 2025_Template.xlsx'

print(f"Inspecting {target_file}...")
try:
    xls = pd.ExcelFile(target_file)
    for sheet in xls.sheet_names:
        df = pd.read_excel(target_file, sheet_name=sheet)
        print(f"Sheet: {sheet}")
        print(f"  Columns: {list(df.columns)}")
except Exception as e:
    print(f"Error: {e}")
