import os
import shutil

# Directories
base_dir = r"d:\DATA SAINS\projek salman"
archive_dir = os.path.join(base_dir, "archive_data")
scripts_dir = os.path.join(base_dir, "scripts")

# Create dirs
os.makedirs(archive_dir, exist_ok=True)
os.makedirs(scripts_dir, exist_ok=True)

# File Categories
files_to_archive = [
    "Data_Dashboard_Final.xlsx",
    "Data_Dashboard_Final_v2.xlsx",
    "FIX 2025_Regenerated.xlsx",
    "FIX 2025_Template.xlsx",
    "New_Outfit_Data.xlsx",
    "New_Outfit_Data_Fixed.xlsx",
    "Product_List_And_Outfit_Sync.xlsx",
    "Synthetic_Production_Complete_v2.xlsx",
    "Synthetic_Production_Data.xlsx",
    "Synthetic_Production_Data_All_Finished.xlsx",
    "Synthetic_Production_Data_All_Finished_Analyzed.xlsx",
    "Synthetic_Production_Data_Analyzed.xlsx",
    "Synthetic_Production_Data_MultiBatch.xlsx",
    "Synthetic_Production_Data_Sorted.xlsx",
    "Synthetic_Production_Final_Costed.xlsx",
    "Synthetic_Production_With_Costs.xlsx",
    "Synthetic_Production_With_HPP.xlsx",
    "Synthetic_Production_With_Quality.xlsx",
    "data test.xlsx"
]

files_to_keep = [
    "Final_OUTFIT_Data_2025.xlsx",
    "FIX 2025.xlsx",
    "Master_Produk_Full.xlsx",
    "Master_Produk_Refined.xlsx",
    "Master_Produk_Refined_v2.xlsx",
    "Master_Warna.xlsx",
    "Struktur_Data_RAW_KPI_Konveksi.docx"
]

print("--- Starting Organization ---")

# 1. Archive Intermediate Files
for f in files_to_archive:
    src = os.path.join(base_dir, f)
    dst = os.path.join(archive_dir, f)
    if os.path.exists(src):
        try:
            shutil.move(src, dst)
            print(f"Archived: {f}")
        except Exception as e:
            print(f"Error archiving {f}: {e}")

# 2. Move Scripts
all_files = os.listdir(base_dir)
for f in all_files:
    if f.endswith(".py") and f != "cleanup_project.py": # Don't move self yet
        src = os.path.join(base_dir, f)
        dst = os.path.join(scripts_dir, f)
        try:
            shutil.move(src, dst)
            print(f"Moved script: {f}")
        except Exception as e:
             print(f"Error moving script {f}: {e}")

print("--- Cleanup Complete ---")
