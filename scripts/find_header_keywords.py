import pandas as pd

f = 'FIX 2025.xlsx'
xls = pd.ExcelFile(f)

def search_keywords(sheet, keywords):
    print(f"Scanning {sheet} for {keywords}...")
    df = pd.read_excel(f, sheet_name=sheet, header=None, nrows=20)
    for r_idx, row in df.iterrows():
        row_str = row.astype(str).tolist()
        matches = [k for k in keywords if any(k.lower() in str(c).lower() for c in row_str)]
        if matches:
            print(f"Found {matches} at Row {r_idx}")
            print(row_str)

search_keywords('Biaya', ['Labor', 'Tenaga Kerja', 'Material', 'Bahan', 'Overhead', 'Cost'])
search_keywords('Produktivitas Penjahit', ['Output', 'Jumlah', 'Penjahit', 'Nama', 'SKU'])
