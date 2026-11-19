# cd /euopen/schmiedc/ecbl_data_upload/notebooks/02_stage_data
#sbatch --job-name=check_identity --mem=4G --time=1:00:00 \
#       --output=/euopen/schmiedc/ecbl_data_upload/logs/check_identity_%j.out \
#       --wrap="/euopen/schmiedc/envs/ecbl-data-upload/bin/python check_plate_identity.py"


"""Check that each staged plate folder really contains the plate the keyfile says.

Per plate in the keyfile, compares three sources of plate identity:
  1. the keyfile (Assay_Plate, batch_date_input)
  2. the name prefix of the TIFF files in <input>/<Assay_Plate>/<date>/Images
  3. the microscope's TimeStamp.csv in <input>/<Assay_Plate>/<date>/Files

Writes one row per plate to OUTPUT and prints the plates that need a look.
"""
import os
import re
from collections import Counter
from datetime import datetime

import pandas as pd

INPUT_DIR = "/euopen/screeningunit/Cellpainting/IMTM/"
KEYFILE = "/euopen/schmiedc/ecbl_data_upload/keyfiles/IMTM_HepG2_keyfile_passed.csv"
OUTPUT = "/euopen/schmiedc/ECBL_restructure/plate_identity_IMTM.tsv"

FIELD_IMAGE = re.compile(r"^(?P<prefix>.+)_[A-P]\d{2}_T\d{4}F\d{3}L\d{2}A\d{2}Z\d{2}C\d{2}\.tif$")
N_CHANNELS = 4
MAX_DAYS_AFTER_FOLDER_DATE = 2   # acquisitions can run overnight


def norm(name):
    """Plate name without spaces/underscores, upper case: 'C1236_R2' -> 'C1236R2'."""
    return re.sub(r"[\s_]", "", str(name)).upper()


def read_timestamp(plate_dir):
    path = os.path.join(plate_dir, "Files", "TimeStamp.csv")
    if not os.path.exists(path):
        return None, 0
    ts = pd.read_csv(path, dtype=str, keep_default_na=False)
    return (ts.iloc[0] if len(ts) else None), len(ts)


key = pd.read_csv(KEYFILE, dtype={"batch_date_input": str})
rows = []

for _, r in key.iterrows():
    plate_dir = os.path.join(INPUT_DIR, r["Assay_Plate"], r["batch_date_input"])
    expected = norm(r["Assay_Plate"])
    problems = []

    # 2. File name prefixes
    prefixes = Counter(m["prefix"] for e in os.scandir(os.path.join(plate_dir, "Images"))
                       if (m := FIELD_IMAGE.match(e.name)))
    n_images = sum(prefixes.values())
    fields_on_disk = n_images // N_CHANNELS
    if len(prefixes) > 1:
        problems.append("several file prefixes")

    # 3. TimeStamp.csv
    ts, ts_rows = read_timestamp(plate_dir)
    ts_plate = ts_barcode = ts_date = ts_sets = ""
    if ts is None:
        problems.append("no TimeStamp.csv")
    else:
        if ts_rows > 1:
            problems.append(f"TimeStamp.csv has {ts_rows} rows")
        ts_plate, ts_barcode = ts.get("plate", ""), ts.get("barcode", "")
        ts_date, ts_sets = ts.get("date", ""), ts.get("no_of_image_sets", "")

        if norm(ts_plate) != expected:
            problems.append("TimeStamp plate differs from keyfile")
        if ts_barcode and set(prefixes) != {ts_barcode}:
            problems.append("file prefix differs from TimeStamp barcode")
        try:
            days = (datetime.strptime(ts_date[:10], "%Y-%m-%d")
                    - datetime.strptime(r["batch_date_input"], "%y%m%d")).days
            if not 0 <= days <= MAX_DAYS_AFTER_FOLDER_DATE:
                problems.append(f"TimeStamp date {days} days from folder date")
        except ValueError:
            problems.append("TimeStamp date not readable")
        if ts_sets.isdigit() and int(ts_sets) != fields_on_disk:
            problems.append(f"image sets {ts_sets} vs {fields_on_disk} fields on disk")

    rows.append({
        "Assay_Plate_Barcode": r["Assay_Plate_Barcode"],
        "file_prefixes": "; ".join(f"{p} ({n})" for p, n in prefixes.most_common()),
        "fields_on_disk": fields_on_disk,
        "ts_plate": ts_plate,
        "ts_barcode": ts_barcode,
        "ts_date": ts_date,
        "ts_image_sets": ts_sets,
        "problems": "; ".join(problems),
    })

df = pd.DataFrame(rows)
df.to_csv(OUTPUT, sep="\t", index=False)

flagged = df[df["problems"] != ""]
print(f"{len(df)} plates checked, {len(flagged)} with findings\n")
print(flagged["problems"].str.split("; ").explode().value_counts().to_string(), "\n")
with pd.option_context("display.max_colwidth", 60, "display.width", 250):
    print(flagged.to_string(index=False))