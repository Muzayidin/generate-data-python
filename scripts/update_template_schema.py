import pandas as pd

output_file = 'FIX 2025_Template.xlsx'

# Define the schema
schema = {
    'Master Karyawan': ['ID_Karyawan', 'Nama_Karyawan', 'Peran', 'Status'],
    'Master Produk': ['SKU_Produk', 'Nama_Produk', 'Kategori_Produk', 'Target_Leadtime', 'Harga_Jual'],
    'Produksi Harian': ['ID_Produksi', 'Tanggal', 'ID_Karyawan', 'SKU_Produk', 'Jumlah_Output', 'Waktu_Mulai', 'Waktu_Selesai', 'Durasi_Pengerjaan'],
    'Quality Control': ['ID_QC', 'Tanggal_Pemeriksaan', 'ID_Produksi', 'SKU_Produk', 'Jumlah_Diperiksa', 'Jumlah_Lolos', 'Jumlah_Cacat', 'Jumlah_Rework', 'Keterangan_Cacat'],
    'Biaya': ['ID_Biaya', 'Tanggal', 'Kategori_Biaya', 'SKU_Produk', 'Deskripsi', 'Nominal_Biaya'],
    'Pengiriman': ['ID_Pengiriman', 'Tanggal_Kirim', 'Tujuan', 'SKU_Produk', 'Jumlah_Kirim', 'Estimasi_Sampai', 'Tanggal_Diterima_Aktual', 'Status']
}

print(f"Creating {output_file} with new schema...")

try:
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        for sheet_name, columns in schema.items():
            # Create an empty DataFrame with these columns
            df = pd.DataFrame(columns=columns)
            df.to_excel(writer, sheet_name=sheet_name, index=False)
            print(f"  - Created sheet: {sheet_name} with columns: {columns}")
            
    print(f"Successfully updated {output_file}")

except Exception as e:
    print(f"Error: {e}")
