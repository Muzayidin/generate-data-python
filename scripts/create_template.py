import pandas as pd
import os

source_file = 'FIX 2025.xlsx'
output_file = 'FIX 2025_Template.xlsx'

print(f"Reading {source_file}...")
try:
    # Read all sheets
    xls = pd.ExcelFile(source_file)
    
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        for sheet_name in xls.sheet_names:
            print(f"Processing sheet: {sheet_name}")
            # Read only the header (0 rows of data)
            df = pd.read_excel(source_file, sheet_name=sheet_name, nrows=0)
            # Write key header only
            df.to_excel(writer, sheet_name=sheet_name, index=False)
            print(f"  - Added headers to {sheet_name}")

    print(f"Successfully created {output_file}")

except Exception as e:
    print(f"Error: {e}")
