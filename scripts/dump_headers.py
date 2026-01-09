import pandas as pd

file_path = "FIX 2025_Regenerated.xlsx"

try:
    xls = pd.ExcelFile(file_path)
    
    with open("headers.txt", "w", encoding="utf-8") as f:
        f.write("--- HEADERS DETECTED ---\n")
        for name in xls.sheet_names:
            if name == 'Notes': continue 
            try:
                # Try header=3 based on prior knowledge
                df = pd.read_excel(file_path, sheet_name=name, header=3)
                df = df.dropna(how='all', axis=1) # Drop fully empty cols
                cols = list(df.columns)
                f.write(f"\nSHEET: '{name}'\n")
                f.write(f"COLS: {cols}\n")
                for i, c in enumerate(cols):
                    f.write(f"  {i}: {c}\n")
                f.write("-" * 20 + "\n")
            except Exception as e:
                f.write(f"Error reading {name}: {e}\n")
    print("Done writing headers.txt")
            
except Exception as e:
    print(f"Main Error: {e}")
