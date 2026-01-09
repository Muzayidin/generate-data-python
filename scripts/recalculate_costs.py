import pandas as pd

# Files
file_in = 'Synthetic_Production_With_HPP.xlsx'
file_out = 'Synthetic_Production_Final_Costed.xlsx'

print(f"Recalculating Costs in {file_in} using HPP standards...")

# 1. Load Data
xls = pd.ExcelFile(file_in)
df_po = pd.read_excel(xls, 'Fact_PO')
df_prod = pd.read_excel(xls, 'Fact_Produksi')
df_hpp = pd.read_excel(xls, 'Dim_HPP_Estimasi')
df_old_cost = pd.read_excel(xls, 'biaya_produksi')

# 2. Prepare HPP Lookup
# Drop duplicates if any (SKU should be unique)
df_hpp = df_hpp.drop_duplicates(subset=['produk_id'])
hpp_map = df_hpp.set_index('produk_id').to_dict('index')

# 3. Recalculate Costs
cost_rows = []

print("Updating cost records...")
for idx, row in df_old_cost.iterrows():
    sku = row['produk_id']
    qty = row['qty_produk']
    
    # Get HPP Standards
    if sku in hpp_map:
        hpp = hpp_map[sku]
        unit_mat = hpp['Biaya_Bahan_Baku']
        unit_acc = hpp['Biaya_Aksesoris']
        unit_labor = hpp['Biaya_Tenaga_Kerja']
        unit_overhead = hpp['Overhead_Pabrik']
    else:
        # Fallback (Should not happen if HPP generated for all)
        unit_mat = 0
        unit_acc = 0
        unit_labor = 0
        unit_overhead = 0
    
    # Calculate Totals
    total_mat = unit_mat * qty
    total_labor = unit_labor * qty
    total_overhead = unit_overhead * qty
    total_other = unit_acc * qty # Put Accessories into 'Other'
    
    # Update row
    new_row = row.copy()
    new_row['material'] = total_mat
    new_row['labor'] = total_labor
    new_row['overhead'] = total_overhead
    new_row['other'] = total_other
    
    cost_rows.append(new_row)

df_new_cost = pd.DataFrame(cost_rows)

# 4. Save
print(f"Saving to {file_out}...")
with pd.ExcelWriter(file_out, engine='openpyxl') as writer:
    # Preserve all existing sheets
    for sheet in xls.sheet_names:
        if sheet != 'biaya_produksi':
            df_old = pd.read_excel(xls, sheet)
            df_old.to_excel(writer, sheet_name=sheet, index=False)
    
    # Write Updated Cost Sheet
    df_new_cost.to_excel(writer, sheet_name='biaya_produksi', index=False)

print("Done. Costs updated based on HPP.")
