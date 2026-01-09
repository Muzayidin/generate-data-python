import pandas as pd

f = 'FIX 2025.xlsx'
print(f"Inspecting '{f}' Headers - RAW Mode")

def inspect_sheet(name):
    print(f"\n--- Sheet: {name} ---")
    df = pd.read_excel(f, sheet_name=name, header=None, nrows=20)
    print(df)

inspect_sheet('Biaya')
inspect_sheet('Produktivitas Penjahit')
