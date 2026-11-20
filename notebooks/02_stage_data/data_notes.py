"""Shared format for data discrepancies found during staging ("data notes").

Each notebook writes one small part file per plate and step into a parts folder.
Notebook 04 assembles them into one table for the upload and the README.
Findings never stop the run; they only describe the data.
"""
import os
import re

import pandas as pd

NOTE_COLUMNS = ["Plate_Map_Name", "Batch", "Category", "Detail"]

# Closed list, so the table reads the same across sites
CATEGORIES = {
    "image_name_mismatch",   # file name prefix does not name the folder plate
    "mixed_image_names",     # several file name prefixes in one plate
    "missing_fields",        # fields not acquired
    "missing_single_cell",   # fields with images but no single-cell data
    "missing_segmentation",  # fields with images but no masks
}


def note(plate_map_name, batch, category, detail):
    """One finding as a row."""
    assert category in CATEGORIES, f"unknown category '{category}'"
    return {"Plate_Map_Name": plate_map_name, "Batch": batch,
            "Category": category, "Detail": detail}


def write_notes(notes, parts_dir, step, plate_map_name):
    """Write one plate's findings from one step to <parts_dir>/<step>_<plate_map_name>.tsv.

    Always writes the file, also when there are no findings, so a rerun
    replaces findings from an earlier run.
    """
    os.makedirs(parts_dir, exist_ok=True)
    path = os.path.join(parts_dir, f"{step}_{plate_map_name}.tsv")
    pd.DataFrame(notes, columns=NOTE_COLUMNS).to_csv(path, sep="\t", index=False)
    return path


def norm_plate(name):
    """Plate name without spaces/underscores, upper case: 'C1236_R2' -> 'C1236R2'."""
    return re.sub(r"[\s_]", "", str(name)).upper()


# Plate number and replicate in a name, e.g. C1241R4, 1230R4, C1262R2rep, IMT01R1
PLATE_IN_NAME = re.compile(r"^[A-Z]*(?P<number>\d+)R(?P<replicate>\d+)")


def classify_prefix(prefix, plate):
    """How a file name prefix relates to the folder plate.

    Returns None if it names the plate, otherwise one of:
    'spelling variant'         same plate number and replicate, written differently
    'other plate or replicate' names a different plate number or replicate
    'no plate in name'         generic name without plate information
    """
    if norm_plate(prefix) == norm_plate(plate):
        return None
    in_prefix = PLATE_IN_NAME.match(norm_plate(prefix))
    in_plate = PLATE_IN_NAME.match(norm_plate(plate))
    if in_prefix is None or in_plate is None:
        return "no plate in name"
    same = (int(in_prefix["number"]) == int(in_plate["number"])
            and int(in_prefix["replicate"]) == int(in_plate["replicate"]))
    return "spelling variant" if same else "other plate or replicate"