import os
import shutil
from huggingface_hub import snapshot_download

print("⏳ Téléchargement du dataset MVTec AD (Metal Nut) depuis Hugging Face...")

dataset_folder = snapshot_download(
    repo_id="MSherbinii/mvtec-ad-metal-nut",
    repo_type="dataset",
    local_dir="temp_dataset"
)

target_dir = os.path.join("dataset", "metal_nut")
os.makedirs("dataset", exist_ok=True)

source_metal_nut = os.path.join("temp_dataset", "metal_nut")
if os.path.exists(source_metal_nut):
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    shutil.move(source_metal_nut, target_dir)
    shutil.rmtree("temp_dataset")
    print(f"✅ Succès ! Dataset extrait et organisé dans : {target_dir}")
else:
    print("Dossier déjà structuré dans temp_dataset.")