# cd /euopen/schmiedc/ecbl_data_upload/notebooks/02_stage_data
# sbatch --job-name=check_prefixes --mem=4G --time=1:00:00 \
#       --output=/euopen/schmiedc/ecbl_data_upload/logs/check_prefixes_%j.out \
#       --wrap="/euopen/schmiedc/envs/ecbl-data-upload/bin/python check_prefixes.py"


import os, re
from collections import Counter
import pandas as pd

input_dir = "/euopen/screeningunit/Cellpainting/IMTM/"
key = pd.read_csv("/euopen/schmiedc/ecbl_data_upload/keyfiles/IMTM_HepG2_keyfile_passed.csv",
                  dtype={"batch_date_input": str})

FIELD_IMAGE = re.compile(r"^(?P<prefix>.+)_[A-P]\d{2}_T\d{4}F\d{3}L\d{2}A\d{2}Z\d{2}C\d{2}\.tif$")
PLATE_IN_NAME = re.compile(r"^([A-Z]+\d+)_?(R\d+)$")   # C1241R1, C1236_R2, IMT01R1

rows = []
for _, r in key.iterrows():
    folder = os.path.join(input_dir, r["Assay_Plate"], r["batch_date_input"], "Images")
    prefixes = Counter(m["prefix"] for e in os.scandir(folder) if (m := FIELD_IMAGE.match(e.name)))
    for prefix, n in prefixes.items():
        m = PLATE_IN_NAME.match(prefix)
        if m is None:
            status = "no plate in name"
        elif m[1] + m[2] == r["Assay_Plate"]:
            status = "ok"
        else:
            status = "OTHER PLATE"
        rows.append({"Assay_Plate_Barcode": r["Assay_Plate_Barcode"], "prefix": prefix,
                     "images": n, "status": status, "n_prefixes": len(prefixes)})

df = pd.DataFrame(rows)
df.to_csv("/euopen/schmiedc/ECBL_restructure/image_name_prefixes_IMTM.tsv", sep="\t", index=False)
print(df["status"].value_counts().to_string(), "\n")
print(df[(df["status"] != "ok") | (df["n_prefixes"] > 1)].to_string(index=False))