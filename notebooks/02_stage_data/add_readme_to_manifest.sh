#!/bin/bash
#
# Add the README of a study component to the upload and to its file list (manifest).
#
# The README is written by hand after notebook 04 has run, so 04 does not list it.
# This script copies the README into the study component folder and appends one row
# with Data_Type "documentation" to <site>_manifest.tsv.
#
# Run from the output directory (the folder that contains EU-OS_ECBL_CP/ and the manifest):
#   bash add_readme_to_manifest.sh <path/to/README.md>
#
# Safe to run again: the README file is replaced, the manifest row is only added once.
#
# Note: if notebook 04 is run again later, it rewrites the manifest without this row and
# stops with "files on disk not in manifest" because of the README. Then run this
# script again after 04 (move the README out of the folder before running 04).

set -euo pipefail

site="IMTM"
readme_source="${1:?usage: bash add_readme_to_manifest.sh <path/to/README.md>}"
readme_upload="EU-OS_ECBL_CP/${site}/README.md"   # path as listed in the manifest
manifest="${site}_manifest.tsv"
n_columns=15                                      # columns of the manifest

# Checks before changing anything
[ -f "$readme_source" ] || { echo "README not found: $readme_source"; exit 1; }
[ -f "$manifest" ]      || { echo "Manifest not found: $manifest (run notebook 04 first)"; exit 1; }
[ -d "$(dirname "$readme_upload")" ] || { echo "Folder not found: $(dirname "$readme_upload")"; exit 1; }

# 1. Copy the README into the study component folder
cp "$readme_source" "$readme_upload"
echo "Copied README to $readme_upload"

# 2. Add the manifest row, unless it is already there
#    Columns: Files, Data_Type, Plate, Replicate, Batch, Well, Channel, Feature_compartment,
#             EOS, SMILES, InChI, InChIKey, ChEMBL, Concentration_uM, Platemap
if cut -f1 "$manifest" | grep -qxF "$readme_upload"; then
    echo "Manifest already lists $readme_upload, row not added again"
else
    NA="not applicable"
    printf '%s\tdocumentation\tmultiple\tmultiple\tmultiple\tmultiple\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
        "$readme_upload" "$NA" "$NA" "$NA" "$NA" "$NA" "$NA" "$NA" "$NA" "$NA" >> "$manifest"
    echo "Added manifest row for $readme_upload"
fi

# 3. Check: every row of the manifest has the same number of columns
bad_rows=$(awk -F'\t' -v n="$n_columns" 'NF != n' "$manifest" | wc -l)
if [ "$bad_rows" -ne 0 ]; then
    echo "ERROR: $bad_rows manifest rows do not have $n_columns columns"
    exit 1
fi
echo "Manifest OK: $(($(wc -l < "$manifest") - 1)) rows, all with $n_columns columns"
tail -1 "$manifest"
