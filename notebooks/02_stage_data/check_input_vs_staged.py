# run it: python check_input_vs_staged.py IMTM_config.json

import os, sys, json, zipfile
from pathlib import Path
import pandas as pd
from sites import image_info

config = json.load(open(sys.argv[1]))
key = pd.read_csv(os.path.join(config["keyfile_directory"], config["filename_keyfile"]),
                  dtype={"batch_date_input": str})
source, cpg = key["source"].iloc[0], key["project_identifier"].iloc[0]
root = Path(config["output_directory"]) / cpg / source

bad = 0
for _, r in key.iterrows():
    raw_dir = os.path.join(config["input_directory"], r["Assay_Plate"], r["batch_date_input"], "Images")
    raw = {n for n in os.listdir(raw_dir) if image_info(source, n)}
    staged = set()
    for z in (root / "images" / r["Batch_Name"] / "images" / r["Assay_Plate_Barcode"]).glob("*.zip"):
        with zipfile.ZipFile(z) as zf:
            staged.update(zf.namelist())
    missing = raw - staged
    if missing:
        bad += 1
        print(f"{r['Plate_Map_Name']}: {len(missing)} raw images not staged, e.g. {sorted(missing)[:3]}")
print(f"{len(key)} plates checked, {bad} with missing images")

