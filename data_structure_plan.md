# Plan Struktur Data - Data Skripsi Slmn (KPI Dashboard)

Dokumen ini merancang struktur database (Schema) untuk mendukung perhitungan 9 KPI utama dan analisis biaya dalam dashboard produksi konveksi.

## 1. Entity Relationship Diagram (ERD) Conceptual

Sistem ini menggunakan **Star Schema** atau **Snowflake Schema** sederhana:
- **Dimensions (Dim)**: Data Master (Produk, Penjahit).
- **Facts (Fact)**: Data Transaksi (Produksi, Biaya, Pengiriman, Quality).

---

## 2. Tabel Dimensi (Master Data)

### **Dim_Produk**
*Menyimpan data unik setiap varian produk (sesuai hasil normalisasi).*
- `SKU_Produk` (PK): Kode unik produk (e.g., CBG-L-012).
- `Nama_Produk`: Nama produk yang sudah dibersihkan.
- `Kategori`: Kategori produk (e.g., Beanbag, Dress).
- `Size`: Ukuran (S, M, L, XL, K).
- `Color`: Warna.

### **Dim_Penjahit**
*Data karyawan penjahit.*
- `ID_Penjahit` (PK)
- `Nama_Penjahit`
- `Status_Kepegawaian` (Tetap/Kontrak)

---

## 3. Tabel Fakta (Transactional Data)

### **Fact_Produksi** (Mendukung KPI 1, 2, 8)
*Mencatat output harian setiap penjahit.*
- `ID_Produksi` (PK)
- `Tanggal`: Date
- `ID_Penjahit` (FK)
- `SKU_Produk` (FK)
- `Jumlah_Output`: Integer (Jumlah pcs yang dijahit)
- `Target_Harian`: Integer (Optional, untuk analisis performa)

### **Fact_LeadTime** (Mendukung KPI 3, 9)
*Mencatat waktu siklus produksi.*
- `ID_Batch` (PK)
- `SKU_Produk` (FK)
- `Tanggal_PO_Masuk`: DateTime
- `Tanggal_Mulai_Jahit`: DateTime
- `Tanggal_Selesai_Jahit`: DateTime
- `Durasi_Menit`: Calculated (Selesai - Mulai)
- `Status_Keterlambatan`: Boolean (Jika Durasi > Standar Leadtime)

### **Fact_Quality** (Mendukung KPI 4)
*Mencatat hasil Quality Control (QC).*
- `ID_QC` (PK)
- `ID_Batch` (FK) atau `Tanggal`
- `SKU_Produk` (FK)
- `Total_Diperiksa`: Integer
- `Jumlah_Lolos`: Integer (Good Qty)
- `Jumlah_Cacat`: Integer (Defect Qty)
- `Jumlah_Rework`: Integer (Bisa diperbaiki)
- `Jenis_Cacat`: String (Optional: Jahitan lepas, noda, dll)

### **Fact_Biaya** (Mendukung KPI 5)
*Mencatat komponen biaya per Batch atau per Bulan.*
- `ID_Biaya` (PK)
- `Periode` (Bulan/Tahun) atau `ID_Batch`
- `SKU_Produk` (FK) - Jika biaya bisa ditarik per produk
- **Komponen Biaya** (Sesuai definisi user):
    - `Cost_Labor`: Decimal (Gaji penjahit, lembur)
    - `Cost_Material`: Decimal (Kain, benang)
    - `Cost_Overhead`: Decimal (Listrik, sewa, maintenance)
    - `Cost_Other`: Decimal (Logistik, marketing)
- `Total_Biaya`: Calculated Sum

### **Fact_Pengiriman** (Mendukung KPI 7, 9)
*Mencatat logistik barang jadi.*
- `ID_Pengiriman` (PK)
- `No_Surat_Jalan`
- `Tanggal_Kirim`: DateTime
- `Tanggal_Sampai`: DateTime
- `Status`: Enum (Dikirim, Sampai, Pending)
- `SKU_Produk` (FK)
- `Jumlah_Kirim`: Integer

### **Fact_Prediksi_SDM** (Mendukung KPI 6)
*Tabel hasil analisis/prediksi.*
- `ID_Prediksi` (PK)
- `SKU_Produk` (FK)
- `Target_Produksi_Qty`: Integer
- `Deadline_Hari`: Integer
- `Butuh_Penjahit`: Integer (Hasil perhitungan/AI)

---

## 4. Mapping KPI ke Data

| No | KPI | Tabel Utama | Kolom Data yang Diambil |
|----|-----|-------------|-------------------------|
| 1 | **Total Output Produksi** | `Fact_Produksi` | Sum(`Jumlah_Output`) Group By Tanggal/Bulan |
| 2 | **Produktivitas Penjahit** | `Fact_Produksi` | Sum(`Jumlah_Output`) Group By `ID_Penjahit`. Ranking Max/Min. |
| 3 | **Waktu Penyelesaian** | `Fact_LeadTime` | Avg(`Durasi_Menit`) Group By `SKU_Produk` |
| 4 | **Kualitas Produk** | `Fact_Quality` | Rate = `Jumlah_Lolos` / `Total_Diperiksa`. |
| 5 | **Biaya Produksi** | `Fact_Biaya` | Sum masing-masing komponen (`Labor`, `Material`, `Overhead`, `Other`). |
| 6 | **Prediksi Tenaga Kerja** | `Fact_Prediksi_SDM` | `Butuh_Penjahit` vs `Target_Produksi_Qty`. |
| 7 | **Status Pengiriman** | `Fact_Pengiriman` | Count per `Status`, Avg(`Tanggal_Sampai` - `Tanggal_Kirim`). |
| 8 | **Kinerja per Waktu** | `Fact_Produksi` | Time Series Chart dari Total Output. |
| 9 | **Keterlambatan** | `Fact_LeadTime` & `Fact_Pengiriman` | Count where `Status_Keterlambatan` = True. |

---

## 5. Definisi Komponen Biaya (Detail)

Untuk memastikan akurasi KPI 5 (Biaya Produksi), data harus diinput dengan kategori berikut:

1.  **Labor (Tenaga Kerja)**
    *   *Direct Cost*. Gaji penjahit, operator mesin, uang lembur.
    *   *Input*: Akumulasi gaji bulanan atau rate per pcs x jumlah output.
2.  **Material (Bahan Baku)**
    *   *Direct Cost*. Kain, benang, kancing, zipper.
    *   *Input*: Harga pokok bahan yang dipakai dalam produksi (COGS Material).
3.  **Overhead (Operasional Pabrik)**
    *   *Indirect Cost*. Listrik pabrik, sewa gedung, service mesin.
    *   *Alokasi*: Dibagi rata ke jumlah unit produksi bulanan.
4.  **Other (Lain-lain)**
    *   *Indirect Cost*. Marketing, pengiriman ke customer, admin kantor.

---

## Kesimpulan
Struktur ini sudah mencakup seluruh kebutuhan data untuk Dashboard Data Skripsi Slmn. Data dari file Excel (`Produktivitas Penjahit`, `Quality`, `Biaya`) perlu di-*load* (ETL) ke dalam struktur tabel di atas agar bisa divisualisasikan.
