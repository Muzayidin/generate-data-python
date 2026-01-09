import pandas as pd

f = 'FIX 2025.xlsx'
sheets = ['Produktivitas Penjahit', 'Biaya', 'Quality', 'Leadtime atau Waktu PO (OUTFIT)', 'Pengiriman Barang']

print(f"Inspecting {f}...")
xls = pd.ExcelFile(f)

for s in sheets:
    if s in xls.sheet_names:
        print(f"\n--- Sheet: {s} ---")
        try:
            # Read a few rows to handle potential header offset
            df = pd.read_excel(f, sheet_name=s, header=None, nrows=10)
            print(df)
        except Exception as e:
            print(f"Error reading {s}: {e}")
    else:
        print(f"\n--- Sheet: {s} NOT FOUND ---")
