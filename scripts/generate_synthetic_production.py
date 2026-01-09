import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# Config
file_in = 'New_Outfit_Data_Fixed.xlsx'
file_out = 'Synthetic_Production_Data_All_Finished.xlsx'

print("--- generating Synthetic Production Data ---")

# 1. Load Data
print("Loading POs and Workers...")
df_outfit = pd.read_excel(file_in, sheet_name='OUTFIT')
df_workers = pd.read_excel(file_in, sheet_name='Dim_Penjahit')
df_master = pd.read_excel(file_in, sheet_name='Produk List')

# 2. Worker Setup (Names Only)
worker_names = df_workers['Nama_Penjahit'].unique().tolist()

# 2. Simulation Setup
start_date = df_outfit['tanggal_mulai'].min()
end_date = datetime(2025, 9, 30) # Fixed end date
simulation_days = (end_date - start_date).days + 1

# Queue management
# We track POs: {po_id: {'sku': sku, 'remaining': qty, 'start_date': date}}
production_log = []
active_pos = [] # List of po_ids
po_status = {} # To track remaining qty

# Initialize PO status
for idx, row in df_outfit.iterrows():
    po_status[row['po_id']] = {
        'sku': row['produk_id'],
        'remaining': row['qty_po'],
        'start_date': row['tanggal_mulai']
    }

# Sort POs by start date to easily add them to active list (optimization)
df_outfit.sort_values('tanggal_mulai', inplace=True)
po_queue = df_outfit.to_dict('records')
queue_idx = 0

print(f"Simulating untill all {len(po_queue)} POs are finished...")

current_date = start_date
while queue_idx < len(po_queue) or active_pos:
    
    # 1. Activate POs that start on or before (Today - 3 Days)
    # Rule: "po baru bisa di kerjakan minimal 3 hari setelah tanggal po"
    # So if PO date is Jan 1, earliest start is Jan 4.
    # Check: po_date + 3 <= current_date
    
    while queue_idx < len(po_queue):
        po = po_queue[queue_idx]
        po_entry_date = po['tanggal_mulai'].date()
        min_start_date = po_entry_date + timedelta(days=3)
        
        if min_start_date <= current_date.date():
            # Add to active list
            active_pos.append(po['po_id'])
            queue_idx += 1
        else:
            # Since queue is sorted by date, we can stop
            break
            
    # Clean up finished POs (Remove ids where remaining <= 0)
    active_pos = [pid for pid in active_pos if po_status[pid]['remaining'] > 0]
    
    # SORT by Priority: Oldest Start Date First
    active_pos.sort(key=lambda pid: po_status[pid]['start_date'])
    
    if not active_pos:
        current_date += timedelta(days=1)
        continue # No work today
        
    # 2. Assign Workers
    # 11 to 20 workers
    num_workers = random.randint(11, 20)
    days_workers = random.sample(worker_names, num_workers)
    
    # 3. Work Distribution
    # Rule: "pekerja mempunyai syarat minimal produksi perhari, yaitu minimal 30 qty"
    # "bisa menyelesaikan batch nya sendiri, bahkan bisa menambah batch lagi" -> Multi-Tasking enabled.
    
    for w_name in days_workers:
        # Check Total Available Qty in Queue
        total_available = sum(po_status[pid]['remaining'] for pid in active_pos)
        
        # Rule: Minimum 30. If available < 30, no new worker starts today.
        if total_available < 30:
            break
            
        # Assign Daily Capacity (Min 45, Max 120 for 12-Hour Shift)
        daily_capacity = random.randint(45, 120)
        
        # Worker works until capacity is drained or queue empty
        while daily_capacity > 0 and active_pos:
            # Pick Highest Priority PO
            picked_pid = active_pos[0]
            info = po_status[picked_pid]
            
            # Determine production amount
            qty_actual = min(daily_capacity, info['remaining'])
            
            if qty_actual > 0:
                # Record Log
                production_log.append({
                    'tanggal': current_date.date(),
                    'nama_penjahit': w_name,
                    'produk_id': info['sku'],
                    'po_id': picked_pid,
                    'qty_dihasilkan': qty_actual
                })
                
                # Update Counters
                info['remaining'] -= qty_actual
                daily_capacity -= qty_actual
                
                # If finished, remove from active queue
                if info['remaining'] <= 0:
                    active_pos.pop(0)
            else:
                 # Should not happen
                active_pos.pop(0)

    # Safeguard against infinite loop
    if current_date.year > 2026:
        print("Stopping simulation: Date exceeded 2026.")
        break

    # Next Day
    current_date += timedelta(days=1)

# 3. Create DataFrame
df_production = pd.DataFrame(production_log)

# 4. Final Adjustments (Sort & Date Format)
# Sort Fact_PO by po_id
df_outfit.sort_values('po_id', inplace=True)
df_outfit['tanggal_mulai'] = df_outfit['tanggal_mulai'].dt.date

# Sort Fact_Produksi by TANGGAL (New Request), then Name, then PO
df_production.sort_values(['tanggal', 'nama_penjahit', 'po_id'], inplace=True)
# Ensure tanggal is date
df_production['tanggal'] = pd.to_datetime(df_production['tanggal']).dt.date

# 5. Save
print(f"Saving to {file_out}...")
with pd.ExcelWriter(file_out, engine='openpyxl') as writer:
    df_master.to_excel(writer, sheet_name='Dim_Produk', index=False)
    df_workers.to_excel(writer, sheet_name='Dim_Penjahit', index=False)
    df_outfit.to_excel(writer, sheet_name='Fact_PO', index=False) 
    df_production.to_excel(writer, sheet_name='Fact_Produksi', index=False)

print(f"Done. Generated {len(df_production)} production records.")
