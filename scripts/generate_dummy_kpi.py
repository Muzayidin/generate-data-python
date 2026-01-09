# ==========================================
# Dummy Data Generator — KPI Produksi Konveksi
# Output: Excel multi-sheet (+ opsional SQLite)
# ==========================================

import random
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

# Optional (kalau belum install, comment saja)
try:
    from faker import Faker
    faker = Faker("id_ID")
except Exception:
    faker = None

# -----------------------
# CONFIG (EDIT DI SINI)
# -----------------------
@dataclass
class Config:
    start_date: date = date(2025, 1, 1)
    end_date: date = date(2025, 9, 30)  # September 30 days
    min_workers: int = 11
    max_workers: int = 20

    # Input master produk based on user request (FIX 2025.xlsx)
    master_excel_path: str = "FIX 2025.xlsx"
    
    # Output
    out_excel_path: str = "FIX 2025_Regenerated.xlsx"

    # Opsional SQLite output
    export_sqlite: bool = False
    sqlite_path: str = "dummy_kpi_konveksi.sqlite"

    seed: int = 42

cfg = Config()

# -----------------------
# HELPERS
# -----------------------
def daterange(d1: date, d2: date):
    cur = d1
    while cur <= d2:
        yield cur
        cur += timedelta(days=1)

def safe_read_master_produk(path: str) -> pd.DataFrame:
    p = Path(path)
    if p.exists():
        try:
            # Sheet 'Produk List' with header at row 3 (index 3)
            df = pd.read_excel(p, sheet_name="Produk List", header=3)
            
            # Map columns: Product -> nama_produk, SKU -> produk_id
            # Also keep Size, Color if available
            col_map = {
                "Product": "nama_produk",
                "SKU": "produk_id", 
                "Size": "size",
                "Color": "color"
            }
            # Rename columns that exist
            df = df.rename(columns={c: col_map[c] for c in df.columns if c in col_map})
            
            # Filter valid rows (must have produk_id)
            if "produk_id" in df.columns:
                df = df.dropna(subset=["produk_id"])
                df["produk_id"] = df["produk_id"].astype(str).str.strip()
                
                # If target_waktu_menit missing, generate it based on category/random
                if "target_waktu_menit" not in df.columns:
                    # Simple heuristic or random
                    # Beanbag ~ 50-70, Sofa ~ 80-100, others ~ 40
                    def estimate_time(row):
                        name = str(row.get("nama_produk", "")).lower()
                        if "sofa" in name: return 90
                        if "beanbag" in name: return 60
                        if "large" in name: return 70
                        if "medium" in name: return 50
                        if "small" in name: return 40
                        return 45
                    
                    df["target_waktu_menit"] = df.apply(estimate_time, axis=1)
                
                df["target_waktu_menit"] = pd.to_numeric(df["target_waktu_menit"], errors="coerce").fillna(60).astype(int)
                return df.reset_index(drop=True)
                
        except Exception as e:
            print(f"Warning: Failed to read 'Produk List' from {path}: {e}")

    # Fallback if file read fails (use the list user provided earlier as backup)
    print("Warning: Using fallback hardcoded data.")
    return pd.DataFrame([
        {"produk_id": "CBG-XL-01", "nama_produk": "Casha Gummy Beanbag Large", "target_waktu_menit": 60},
        {"produk_id": "CBTW-M-01", "nama_produk": "Casha Beanbag Triangle Waterproof Medium", "target_waktu_menit": 50},
        # ... minimal fallback
    ])

def make_worker_names(n: int):
    if faker:
        return [faker.first_name() for _ in range(n)]
    # fallback sederhana kalau faker tidak tersedia
    base = ["Andi", "Budi", "Sari", "Rina", "Doni", "Ayu", "Rudi", "Lia", "Tono", "Dewi", "Fajar", "Nina", "Rizky", "Putri", "Bayu", "Wulan"]
    random.shuffle(base)
    # kalau kurang, tambahin suffix
    names = []
    i = 0
    while len(names) < n:
        names.append(base[i % len(base)] + ("" if i < len(base) else f" {i+1}"))
        i += 1
    return names[:n]

def skill_profile():
    # distribusi skill
    r = random.random()
    if r < 0.25:
        return "Junior", 0.80   # lebih lambat
    elif r < 0.75:
        return "Middle", 1.00
    else:
        return "Senior", 1.15   # lebih cepat

# -----------------------
# GENERATOR
# -----------------------
def generate(cfg: Config):
    random.seed(cfg.seed)
    np.random.seed(cfg.seed)

    # Master Produk
    master_produk = safe_read_master_produk(cfg.master_excel_path)
    if master_produk.empty:
        print("Error: No product data found. Aborting.")
        return

    produk_ids = master_produk["produk_id"].tolist()
    target_menit_map = dict(zip(master_produk["produk_id"], master_produk["target_waktu_menit"]))

    # Master Penjahit (11–20)
    n_workers = random.randint(cfg.min_workers, cfg.max_workers)
    names = make_worker_names(n_workers)

    penjahit_rows = []
    worker_speed = {}  # penjahit_id -> multiplier
    for i, nm in enumerate(names, start=1):
        pid = f"P{i:03d}"
        lvl, mult = skill_profile()
        tarif = 85000
        penjahit_rows.append(
            {
                "penjahit_id": pid,
                "nama_penjahit": nm,
                "skill_level": lvl,
                "status": "Aktif",
                "tarif_harian": int(tarif),
            }
        )
        worker_speed[pid] = mult

    master_penjahit = pd.DataFrame(penjahit_rows)

    # Buat PO (pesanan masuk) sepanjang periode
    # logika: setiap minggu ada beberapa PO per produk
    po_rows = []
    po_internal = []  # untuk simulasi
    po_counter = 1

    all_days = list(daterange(cfg.start_date, cfg.end_date))
    for week_start_idx in range(0, len(all_days), 7):
        week_days = all_days[week_start_idx:week_start_idx + 7]
        order_day = random.choice(week_days)

        # berapa PO minggu ini
        num_pos = random.randint(2, 5)
        for _ in range(num_pos):
            produk_id = random.choice(produk_ids)
            qty_po = int(np.random.randint(60, 220))  # qty PO realistis
            # target lead time (hari) berdasar kompleksitas produk
            base_lt = {min(target_menit_map.values()): 5, max(target_menit_map.values()): 10}.get(target_menit_map[produk_id], 7)
            target_lt = int(np.clip(base_lt + np.random.randint(-2, 4), 3, 14))

            po_id = f"PO{po_counter:04d}"
            po_counter += 1

            planned_finish = order_day + timedelta(days=target_lt)
            po_internal.append(
                {
                    "po_id": po_id,
                    "produk_id": produk_id,
                    "tanggal_mulai": order_day,
                    "qty_po": qty_po,
                    "target_lt": target_lt,
                    "planned_finish": planned_finish,
                    "remaining": qty_po,
                    "actual_finish": None,
                }
            )

    # Simulasikan produksi harian untuk menyelesaikan PO
    # menghasilkan fact: produktivitas_penjahit (tanpa po_id, tapi konsisten secara agregat)
    prod_rows = []
    # Simulasikan produksi harian
    # -----------------------------------------------
    # PREPARE LISTS FOR NEW SCHEMA TABLES
    # -----------------------------------------------
    # 1. Biaya: ['Unnamed: 2', 'Tanggal', 'Produk', 'Qty Produksi', 'Biaya Gaji', 'Banyak Orang', 'Biaya Lain', 'Total Biaya', 'Jenis Biaya Lain', 'SKU', 'Time', 'Produktivitas', ...]
    biaya_rows = []

    # 2. Quality: ['Date', 'Product Name', 'Qty Inspected', 'Qty Defect', 'Qty OK', 'Notes', 'SKU', 'Time']
    quality_rows = []

    # 3. Produktivitas Penjahit: ['Unnamed: 2', 'Nama Penjahit', 'Tanggal', 'Nama Produk', 'Jumlah Dihasilkan', 'Total Output Harian', 'Penjahit Paling Cepat', 'Penjahit Paling Lambat', 'Prediksi Penjahit untuk 100pcs', 'SKU Key', ...]
    prod_rows = []

    # 4. Leadtime: ['01 Januari 2025', ...] (Using standard naming for now but aligned with content)
    # We will use headers: ['PO ID', 'Produk', 'Tanggal Masuk', 'Tanggal Selesai', 'Leadtime (Hari)', 'Status', 'Qty', 'SKU']
    leadtime_rows = []
    
    # 5. Pengiriman: ['Nomor Surat Jalan', 'Tanggal Pengiriman', 'Pengirim', 'Penerima', 'Tujuan Pengiriman', 'Nama Produk', 'Jumlah Barang', 'Satuan', 'Berat', 'Kendaraan', 'Nama Pengemudi', 'Status Pengiriman', 'SKU Produk', 'Waktu Keberangkatan', 'Waktu Tiba']
    pengiriman_rows = []


    # COST CONSTANTS
    unit_material = {pid: np.random.randint(15000, 45000) for pid in produk_ids}
    overhead_daily_base = 400000 
    
    # -----------------------------------------------
    # PRODUCTION LOOP
    # -----------------------------------------------
    ship_counter = 1
    
    for d in all_days:
        # pilih PO yang sudah masuk dan belum selesai
        active_pos = [p for p in po_internal if p["tanggal_mulai"] <= d and p["remaining"] > 0]
        
        # Determine daily workers (11-20)
        hadir = random.sample(master_penjahit["penjahit_id"].tolist(),
                              k=max(1, int(np.clip(np.random.normal(n_workers * 0.9, 1.5), 6, n_workers))))
        
        daily_output_by_worker = {wid: 0 for wid in hadir}
        daily_prod_total = 0
        
        # Production Logic
        if active_pos:
             for wid in hadir:
                weights = np.array([p["remaining"] for p in active_pos], dtype=float)
                total_w = weights.sum()
                if total_w <= 0: continue
                
                chosen_po = np.random.choice(active_pos, p=weights/total_w)
                pid = chosen_po["produk_id"]
                target_m = target_menit_map.get(pid, 60)
                speed = worker_speed[wid]
                
                work_minutes = int(np.clip(np.random.normal(420, 60), 240, 540))
                est_qty = int(max(1, (work_minutes / target_m) * speed * np.random.uniform(0.85, 1.10)))
                qty = min(est_qty, chosen_po["remaining"])
                
                if qty > 0:
                    chosen_po["remaining"] -= qty
                    daily_output_by_worker[wid] += qty
                    daily_prod_total += qty
                    
                    if chosen_po["remaining"] <= 0 and chosen_po["actual_finish"] is None:
                        chosen_po["actual_finish"] = d
                    
                    # LOG PRODUKTIVITAS ROW
                    w_name = next(w["nama_penjahit"] for w in penjahit_rows if w["penjahit_id"] == wid)
                    p_name = next(m["nama_produk"] for i, m in master_produk.iterrows() if m["produk_id"] == pid)
                    
                    # Estimate prediction (just random logic for dummy)
                    pred_100 = 100 / (qty+1) * 8 # rough hours estimate
                    
                    prod_rows.append({
                        "Unnamed: 2": None, # Spacer based on schema
                        "Nama Penjahit": w_name,
                        "Tanggal": d,
                        "Nama Produk": p_name,
                        "Jumlah Dihasilkan": qty,
                        "Total Output Harian": 0, # To be filled later (agg)
                        "Penjahit Paling Cepat": "-", # Agg later
                        "Penjahit Paling Lambat": "-", # Agg later
                        "Prediksi Penjahit untuk 100pcs": f"{pred_100:.1f} Jam",
                        "SKU Key": pid
                    })

        if daily_prod_total > 0:
            # Aggregate biaya
            biaya_gaji = len(hadir) * 85000
            
            # Calculate total material cost for the day
            # based on what was produced
            biaya_material = 0
            for pid, qty in daily_output_by_worker.items():
                # This logic was missing in previous snippet, need to track produced items properly first
                # Refactoring main loop slightly to track (pid, qty) sum per day
                pass 
            
            # Re-collect daily production per product
            daily_product_counts = {}
            for wid, qty in daily_output_by_worker.items():
                if qty > 0:
                    # Approximation: one worker usually works on 1 product/PO in this sim loop 
                    # but logic allows multi. Let's start precise tracking in loop if needed.
                    pass

            # Since calculation details were inside the worker loop, we need to aggregate them correctly
            # Let's use `prod_rows` (daily logs) to sum up material costs
            todays_logs = [r for r in prod_rows if r["Tanggal"] == d]
            biaya_material = sum(unit_material.get(r["SKU Key"], 0) * r["Jumlah Dihasilkan"] for r in todays_logs)
            
            biaya_overhead = overhead_daily_base + np.random.randint(0, 50000)
            biaya_lain = np.random.randint(20000, 80000) # "Other" cost (distinct from overhead)
            
            # Pick a representative product
            if active_pos:
                rep_pid = active_pos[0]["produk_id"]
                rep_pname = next(m["nama_produk"] for i, m in master_produk.iterrows() if m["produk_id"] == rep_pid)
            else:
                rep_pid = "-"
                rep_pname = "-"

            # FIND BEST & WORST TAILOR
            # Based on qty produced today (simplified metric for "speed")
            if todays_logs:
                # Group by tailor name to summing up
                tailor_perf = {}
                for r in todays_logs:
                    tn = r["Nama Penjahit"]
                    tailor_perf[tn] = tailor_perf.get(tn, 0) + r["Jumlah Dihasilkan"]
                
                sorted_tailors = sorted(tailor_perf.items(), key=lambda x: x[1])
                worst_tailor = sorted_tailors[0][0]  # Min produced
                best_tailor = sorted_tailors[-1][0]  # Max produced
                
                # Update rows for this day with the info (or just leave it in one row? User asked for columns)
                # Typically this data is aggregated, but let's fill it in the transaction rows as requested
                for r in prod_rows:
                    if r["Tanggal"] == d:
                        r["Total Output Harian"] = daily_prod_total
                        r["Penjahit Paling Cepat"] = best_tailor
                        r["Penjahit Paling Lambat"] = worst_tailor

            biaya_rows.append({
                "Unnamed: 2": None,
                "Tanggal": d,
                "Produk": rep_pname,
                "Qty Produksi": daily_prod_total,
                "Biaya Gaji": biaya_gaji,
                "Banyak Orang": len(hadir),
                "Biaya Lain": biaya_lain, # As "Other"
                "Total Biaya": biaya_gaji + biaya_material + biaya_overhead + biaya_lain,
                "Jenis Biaya Lain": random.choice(["Distribusi", "Iklan", "Administrasi"]),
                "SKU": rep_pid,
                "Time": target_menit_map.get(rep_pid, 0),
                "Produktivitas": f"{daily_prod_total/len(hadir):.1f} pcs/org",
                # NEW COLUMNS asked by User
                "Biaya Bahan Baku": biaya_material,
                "Biaya Overhead": biaya_overhead
            })
            
            # QUALITY LOGGING (Per Day Aggregate)
            defect_rate = 0.04
            qty_defect = int(daily_prod_total * defect_rate)
            qty_ok = daily_prod_total - qty_defect
            
            quality_rows.append({
                "Date": d,
                "Product Name": rep_pname,
                "Qty Inspected": daily_prod_total,
                "Qty Defect": qty_defect,
                "Qty OK": qty_ok,
                "Notes": "Ok" if qty_defect < 5 else "Check machine",
                "SKU": rep_pid,
                "Time": target_menit_map.get(rep_pid, 0)
            })

    # -----------------------------------------------
    # FINALIZE TABLES
    # -----------------------------------------------
    df_prod = pd.DataFrame(prod_rows)
    # Fill aggregate columns in productivity if needed (simplified here for brevity)
    
    df_biaya = pd.DataFrame(biaya_rows)
    df_quality = pd.DataFrame(quality_rows)
    
    # LEADTIME & SHIPMENT
    for p in po_internal:
        if p["actual_finish"]:
            finish_date = p["actual_finish"]
            p_name = next(m["nama_produk"] for i, m in master_produk.iterrows() if m["produk_id"] == p["produk_id"])
            
            leadtime_days = (finish_date - p["tanggal_mulai"]).days
            
            # Leadtime Table
            leadtime_rows.append({
                "PO ID": p["po_id"],
                "Produk": p_name,
                "Tanggal Masuk": p["tanggal_mulai"],
                "Tanggal Selesai": finish_date,
                "Leadtime (Hari)": leadtime_days,
                "Status": "Selesai" if leadtime_days <= p["target_lt"] + 2 else "Late",
                "Qty": p["qty_po"],
                "SKU": p["produk_id"]
            })
            
            # Shipment
            shipping_date = finish_date + timedelta(days=random.randint(1, 3))
            
            pengiriman_rows.append({
                "Nomor Surat Jalan": f"SJ-{ship_counter:03d}",
                "Tanggal Pengiriman": shipping_date,
                "Pengirim": "Gudang Utama",
                "Penerima": random.choice(["Toko A", "Distributor B", "Cabang C"]),
                "Tujuan Pengiriman": random.choice(["Jakarta", "Surabaya", "Bandung", "Semarang"]),
                "Nama Produk": p_name,
                "Jumlah Barang": p["qty_po"],
                "Satuan": "Pcs",
                "Berat": f"{p['qty_po']*0.5:.1f} kg",
                "Kendaraan": random.choice(["Truck", "Van", "Pickup"]),
                "Nama Pengemudi": random.choice(["Budi", "Joko", "Slamet"]),
                "Status Pengiriman": "Terkirim",
                "SKU Produk": p["produk_id"],
                "Waktu Keberangkatan": "08:00",
                "Waktu Tiba": "16:00"
            })
            ship_counter += 1

    df_leadtime = pd.DataFrame(leadtime_rows)
    df_pengiriman = pd.DataFrame(pengiriman_rows)

    # -----------------------
    # SAVE TO EXCEL
    # -----------------------
    out_path = Path(cfg.out_excel_path)
    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        # Rename columns back to original English headers for export
        mp_export = master_produk.rename(columns={
            "nama_produk": "Product",
            "produk_id": "SKU",
            "size": "Size",
            "color": "Color"
        })
        # Use exact sheet names from FIX 2025.xlsx with startrow=3
        mp_export.to_excel(writer, sheet_name="Produk List", index=False, startrow=3)
        
        df_biaya.to_excel(writer, sheet_name="Biaya", index=False, startrow=3)
        df_quality.to_excel(writer, sheet_name="Quality", index=False, startrow=3)
        df_prod.to_excel(writer, sheet_name="Produktivitas Penjahit", index=False, startrow=3)
        df_leadtime.to_excel(writer, sheet_name="Leadtime atau Waktu PO (OUTFIT)", index=False, startrow=3)
        df_pengiriman.to_excel(writer, sheet_name="Pengiriman Barang", index=False, startrow=3)

    print(f"✅ Selesai! File output: {out_path.resolve()}")

if __name__ == "__main__":
    generate(cfg)
