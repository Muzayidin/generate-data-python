import pandas as pd

template_file = 'FIX 2025_Template.xlsx'
source_file = 'FIX 2025.xlsx'

print(f"--- Inspecting {template_file} ---")
try:
    df_temp = pd.read_excel(template_file)
    print("Template Columns:", df_temp.columns.tolist())
    print("Template Sample:\n", df_temp.head())
except Exception as e:
    print("Error reading template:", e)

print(f"\n--- Inspecting {source_file} (First few rows raw) ---")
try:
    # Read without header first to see layout
    df_src = pd.read_excel(source_file, sheet_name='Produk List', header=None, nrows=10)
    print(df_src)
except Exception as e:
    print("Error reading source:", e)
