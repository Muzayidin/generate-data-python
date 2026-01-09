# Rangkuman Proyek: Pembuatan Data Sintetis Konveksi

Dokumen ini merangkum langkah-langkah yang telah dilakukan untuk menghasilkan, menganalisis, dan menyusun dataset produksi garmen untuk dashboard.

## 1. Pembuatan & Simulasi Data (Data Generation)

### A. Data Master & PO
- **Dim_Penjahit**: Dibuat data 20 penjahit sintetis.
- **Fact_PO**: Dibuat ~2.600 Purchase Order (PO) untuk periode Jan-Sep 2025.
    - **Logika**: SKU disinkronkan dengan `Master_Produk_Refined_v2.xlsx`.
    - **Batasan**: Minimal Order Quantity (MOQ) ditetapkan **30 pcs**.

### B. Simulasi Produksi (Core Engine)
Kami mensimulasikan log produksi harian (`Fact_Produksi`) menggunakan sistem "Priority Queue".
- **Logika Utama**:
    - **FIFO**: PO terlama dikerjakan lebih dulu.
    - **Lead Time**: Buffer persiapan bahan 3 hari (Pengerjaan dimulai `Tgl PO + 3 hari`).
    - **Max Lead Time**: Produksi diprioritaskan selesai dalam 30 hari.
    - **Shift 12 Jam** (Revisi Akhir):
        - Kapasitas Penjahit: **45 - 120 unit/hari**.
        - Rata-rata Output: ~80 unit/hari.
    - **Multi-Tasking**: Penjahit dapat mengerjakan beberapa PO dalam satu hari.
- **Batasan (Constraints)**:
    - Minimal produksi harian: **30 unit**.
    - Penyelesaian: **100% PO** berhasil diselesaikan.

### C. Pengayaan Data (Data Enrichment)
Tabel fakta tambahan berdasarkan hasil simulasi:

1.  **Quality Control (Sheet `Quality`)**
    - Logika: ~15% batch memiliki produk cacat (~1-8%).
    - Jenis Cacat: "Jahitan Lepas", "Noda Minyak", "Kancing Hilang", atau "OK".

2.  **Estimasi HPP (Sheet `Dim_HPP_Estimasi`)**
    - Rincian HPP per SKU (Beanbag, Scrubs, Baju Anak).
    - Komponen: Biaya Bahan (Yield * Harga), Tenaga Kerja (Waktu * Upah), Overhead (15%).

3.  **Biaya Produksi (Sheet `biaya_produksi`)**
    - **Rumus**: `Qty PO` × `HPP` (Material, Labor, Overhead).

## 2. Analisis Performa
Metrik kinerja yang dihasilkan:
- **`Analisa_Penjahit`**: Output Total, Hari Kerja, dan Kecepatan Harian (Avg/Hari).
- **`Analisa_Produk`**: Rata-rata Output Harian per SKU.

## 3. Hasil Akhir & Organisasi File

### File Utama: `Final_OUTFIT_Data_2025.xlsx`
- **Sheet 1**: `Leadtime atau Waktu PO (OUTFIT)` (Gabungan PO + Analisis).
- **Sheet Lain**: `Fact_Produksi`, `Quality`, `biaya_produksi`, `Dim_HPP_Estimasi`, `Dim_Produk`, `Dim_Penjahit`.

### Struktur Folder
- **`./` (Root)**: File Data Final & Master Asli.
- **`./archive_data/`**: Arsip file Excel sementara.
- **`./scripts/`**: Kumpulan script Python (`generate_*.py`, dll).
