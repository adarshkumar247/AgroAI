import os
import shutil

data_dir = r"C:\agrofield\backend\data"
removed = []

for folder in sorted(os.listdir(data_dir)):
    fpath = os.path.join(data_dir, folder)
    if os.path.isdir(fpath):
        count = len([f for f in os.listdir(fpath) if f.lower().endswith((".jpg", ".jpeg", ".png"))])
        if count == 0:
            shutil.rmtree(fpath)
            removed.append(folder)
            print(f"Removed empty folder: {folder}")

print(f"\nRemoved {len(removed)} empty folders")
print("Remaining classes:")
for folder in sorted(os.listdir(data_dir)):
    fpath = os.path.join(data_dir, folder)
    if os.path.isdir(fpath):
        count = len([f for f in os.listdir(fpath) if f.lower().endswith((".jpg", ".jpeg", ".png"))])
        print(f"  {folder:<40} | {count:>4} images")
