# TODO: Create site specific create_load_data function
# TODO: Verify and test FMP data
# TODO: USC

"""Site-specific settings for the staging notebooks 01-04 (lives next to data_notes.py).

The dicts have the same names the notebooks used before, keyed by source.
Add a site: add one entry to each dict, then run check_site() on one plate.
IMTM entries are copied unchanged from the notebooks, so IMTM can be re-run as before.
"""
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROWS = "ABCDEFGHIJKLMNOP"

# --- Raw image names -------------------------------------------------------
# Named groups: field, channel, and either well (A01) or row + col (Harmony r01c01).
# Optional group: prefix (the barcode typed at the microscope, IMTM only).
IMAGE_NAME_PATTERN = {
    # Yokogawa CV8000, e.g. C1230R2_A01_T0001F001L01A01Z01C04.tif
    "IMTM": re.compile(
        r"^(?P<prefix>.+)_(?P<well>[A-P]\d{2})_T\d{4}F(?P<field>\d{3})"
        r"L\d{2}(?P<action>A\d{2})Z\d{2}(?P<channel>C\d{2})\.tif$"),
    # Opera Phenix / Harmony, e.g. r01c01f01p01-ch1sk1fk1fl1.tiff   -> Verified
    "MEDINA": re.compile(
        r"^r(?P<row>\d{2})c(?P<col>\d{2})f(?P<field>\d{2})p\d{2}"
        r"-ch(?P<channel>\d+)sk\d+fk\d+fl\d+\.tiff$"),
    # FMP Phenix e.g. r01c01f01p01-ch1sk1fk1fl1.tiff   -> Verified
    "FMP": re.compile(
        r"^r(?P<row>\d{2})c(?P<col>\d{2})f(?P<field>\d{2})p\d{2}"
        r"-ch(?P<channel>\d+)sk\d+fk\d+fl\d+\.tiff$"), 
}

# Channel token in the file name -> stain name
CHANNEL_MAP = {
    "IMTM": {"C01": "DNA", "C02": "ER", "C03": "AGP", "C04": "Mito"},
    "MEDINA": {"1": "DNA", "2": "ER", "3": "Mito", "4": "AGP"},   # Confirmed different mapping
    "FMP": {"1": "DNA", "2": "ER", "3": "AGP", "4": "Mito"},   # Confirmed from Load_Images_for_Analysis.csv
}

# Zip for files whose names BIA does not accept
INVALID_NAMES_ZIP = {
    "IMTM": "{barcode}_additional_files.zip",
    "MEDINA": "{barcode}_additional_files.zip",
    "FMP": "{barcode}_additional_files.zip",
}

# --- Segmentation masks (notebook 03 and 04) --------------------------------
# Mask names in CP_Output/Images. Named groups: plate, well, site, suffix

MASK_PATTERN = {
    "IMTM": re.compile(
        r"^(?P<prefix>.+)_(?P<plate>[A-Z]+\d+R\d+)_(?P<well>[A-P]\d{2})"
        r"_s(?P<site>\d+)--(?P<suffix>.+)\.png$"),
    "MEDINA": re.compile(   # Verified against test data
        r"^(?P<prefix>.+)_(?P<plate>[A-Z]+\d+R\d+)_(?P<well>[A-P]\d{2})"
        r"_s(?P<site>\d+)--(?P<suffix>.+)\.png$"),
    "FMP": re.compile(   # Verified against test data
        r"^(?P<prefix>.+)_(?P<plate>[A-Z]+\d+R\d+)_(?P<well>[A-P]\d{2})"
        r"_s(?P<site>\d+)--(?P<suffix>.+)\.png$"),
}

# Mask suffix -> object name
MASK_OBJECT = {
    "IMTM": {"Objects_Nuclei": "Nuclei", "Objects_Cells": "Cells", "Outline_Mito_Skeleton": "Skeleton"},
    "MEDINA": {"Objects_Nuclei": "Nuclei", "Objects_Cells": "Cells", "Outline_Mito_Skeleton": "Skeleton"},  # Verified against test data
    "FMP": {"Objects_Nuclei": "Nuclei", "Objects_Cells": "Cells", "Outline_Mito_Skeleton": "Skeleton"},  # Verified against test data
}

# New mask name inside the zip: <plate>_<well>_ plus the site's field token from the image names
MASK_NAME = {
    "IMTM": "{plate}_{well}_T0001F{site:03d}--{suffix}.png",     # images: ..._A01_T0001F001L01...
    "MEDINA": "{plate}_{well}_f{site:02d}p01--{suffix}.png",      # images: r01c01f01p01-ch1...
    "FMP": "{plate}_{well}_f{site:02d}p01--{suffix}.png",      # images: r01c01f01p01-ch1...
}

# Reads well and field back from a renamed mask (notebook 04: FIELD_KEY = MASK_FIELD_KEY[source])
MASK_FIELD_KEY = {
    "IMTM": re.compile(r"_(?P<well>[A-P]\d{2})_T\d{4}F(?P<field>\d{3})"),
    "MEDINA": re.compile(r"_(?P<well>[A-P]\d{2})_f(?P<field>\d{2})p\d{2}--"),
    "FMP": re.compile(r"_(?P<well>[A-P]\d{2})_f(?P<field>\d{2})p\d{2}--"), 
}

# Object -> stain of the image it was segmented on
OBJECT_CHANNEL = {
    "IMTM": {"Nuclei": "DNA", "Cells": "ER", "Skeleton": "Mito"},
    "MEDINA": {"Nuclei": "DNA", "Cells": "ER", "Skeleton": "Mito"},   # Uses same CP pipeline verified
    "FMP": {"Nuclei": "DNA", "Cells": "ER", "Skeleton": "Mito"},   # Uses same CP pipeline verified
}



def image_info(source, name):
    """dict(prefix, well, field, stain) for a raw well image, None for any other file.

    well is always A01-style, field an int, stain None if the channel is not in CHANNEL_MAP.
    prefix is None for sites whose names carry no barcode (Harmony).
    """
    m = IMAGE_NAME_PATTERN[source].search(name)
    if m is None:
        return None
    g = m.groupdict()
    well = g.get("well") or f"{ROWS[int(g['row']) - 1]}{int(g['col']):02d}"
    return {"prefix": g.get("prefix"),
            "well": well,
            "field": int(g["field"]),
            "stain": CHANNEL_MAP[source].get(g["channel"])}


# --- Checks before adding a site ----------------------------------------------
def channel_names_from_index(index_xml):
    """{channel id: channel name} from a Harmony Index.idx.xml, to fill CHANNEL_MAP."""
    root = ET.parse(index_xml).getroot()
    names = {}
    for entry in root.iter():
        if entry.tag.endswith("Entry") and entry.get("ChannelID"):
            name = entry.find("{*}ChannelName")
            if name is not None and name.text:
                names[entry.get("ChannelID")] = name.text.strip()
    return dict(sorted(names.items(), key=lambda kv: int(kv[0])))


def check_site(source, images_folder):
    """Dry run on one raw Images folder: wells, fields, stains, unmatched files."""
    files = sorted(p.name for p in Path(images_folder).iterdir() if p.is_file())
    infos = {n: image_info(source, n) for n in files}
    images = {n: i for n, i in infos.items() if i is not None}
    unknown = [n for n, i in images.items() if i["stain"] is None]
    print(f"{len(files)} files, {len(images)} well images")
    print(f"wells: {len({i['well'] for i in images.values()})}, "
          f"fields: {sorted({i['field'] for i in images.values()})}, "
          f"stains: {sorted({i['stain'] for i in images.values() if i['stain']})}")
    print(f"unknown channel: {len(unknown)} {unknown[:3]}")
    print(f"other files: {[n for n, i in infos.items() if i is None][:10]}")