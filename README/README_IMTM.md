# EU-OS_ECBL_CP – Cell Painting of the EU-OPENSCREEN ECBL in HepG2 cells

> **Draft.** Items marked `[TODO]` still need to be filled in or confirmed.

## Overview

This dataset contains Cell Painting images and derived data for the EU-OPENSCREEN
European Chemical Biology Library (ECBL), screened in HepG2 cells. Each partner site
is deposited as its own study component.

| | |
|---|---|
| Project identifier | `EU-OS_ECBL_CP` |
| Cell line | HepG2 |
| Study components | IMTM  |
| Plate format | 384-well |
| Channels | DNA, ER, AGP, Mito (no RNA channel) |
| Accession | `[TODO: BioImage Archive accession]` |
| Related data | `[TODO: ECBD accession for aggregated / consensus profiles]` |
| Licence | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Citation | `[TODO]` |
| Contact | schmied@fmp-berlin.de or https://forum.image.sc/u/schmiedc/|

The folder layout follows the
[Cell Painting Gallery](https://broadinstitute.github.io/cellpainting-gallery/data_structure.html).
Original microscope images are unchanged; they are only packaged into zip files
(see *Images* below).

## Folder structure

```
EU-OS_ECBL_CP/
└── <site>/                                   e.g. IMTM
    ├── images/
    │   └── <batch>/                          e.g. 2025_01_08_Batch34_HepG2
    │       ├── illum/
    │       │   └── <Plate_Map_Name>/         <Plate_Map_Name>_Illum<Channel>.npy
    │       └── images/
    │           └── <Assay_Plate_Barcode>/
    │               ├── <Plate_Map_Name>_<Well>_<Channel>.zip
    │               └── additional microscope files (shading correction, metadata)
    └── workspace/
        ├── metadata/
        │   ├── data_notes.tsv                 discrepancies found during preparation
        │   ├── external_metadata/external_metadata.tsv
        │   └── platemaps/<batch>/
        │       ├── barcode_platemap.csv
        │       └── platemap/<Plate_Map_Name>.txt
        ├── load_data_csv/<batch>/<Plate_Map_Name>/
        │   ├── load_data.csv
        │   └── load_data_with_illum.csv
        ├── quality_control/<batch>/<Plate_Map_Name>/quality_control.zip
        ├── profiles/<batch>/<Plate_Map_Name>/   aggregated profiles (one CSV per plate)
        └── analysis/<batch>/<Plate_Map_Name>/analysis/<Plate_Map_Name>-<Well>/
            ├── <Plate_Map_Name>-<Well>_SingleCellData_<Compartment>.csv
            └── outlines/<Plate_Map_Name>_<Well>_<Object>.zip
```

**Naming keys**
- `Assay_Plate_Barcode`: plate barcode plus acquisition date, e.g. `C1230R2_250108`
- `Plate_Map_Name`: plate and replicate, e.g. `C1230_R2`
- `barcode_platemap.csv` links the two.

## Images

To keep the number of files manageable, the original TIFF images are packaged into
**one zip per well and channel**, e.g. `C1230_R2_A01_DNA.zip`.

- The zips are **flat** (no folders inside) and contain the **original TIFF files,
  byte-for-byte unchanged**, under their original microscope file names.
- Compression is lossless (Deflate). Each file carries a CRC-32 checksum that is
  verified on extraction.
- Each zip contains all imaged fields of that well for that channel. The number of
  fields per well can vary; `load_data.csv` lists the fields of each well.

### Original image file names and plate identity

**Plate identity is given by the folder structure and the file lists** (columns `Plate`
and `Replicate`), as confirmed by the imaging site. Do not derive the plate from the
TIFF file names.

The microscope starts every file name with the barcode entered at acquisition. For some
plates this barcode is wrong or generic. The original file names were kept unchanged, so
these TIFFs carry a name that does not match their plate.

The following 16 plates matter most, because their file names point to **another plate
or replicate** of this dataset:

| Plate (folder) | File names start with | Kind |
|---|---|---|
| C1241R4 | `C1241R1` (3 files `C1241R4`) | wrong replicate |
| C1244R4 | `C1244R1` | wrong replicate |
| C1245R1 | `C1244R2` | wrong plate and replicate |
| C1235R3 | `C1230 R14` | session counter |
| C1237R3 | `C1230 R15` | session counter |
| C1242R2 | `C1230 R16` | session counter |
| C1241R2 | `C1230 R17` | session counter |
| C1240R2 | `C1230 R18` | session counter |
| C1232R3 | `C1230 R21` | session counter |
| C1233R3 | `C1230 R22` | session counter |
| C1238R3 | `C1230 R23` | session counter |
| C1239R3 | `C1230 R24` | session counter |
| C1237R1 | `C1230 R27` | session counter |
| C1240R3 | `C1230 R28` | session counter |
| C1241R3 | `C1230 R29` | session counter |
| C1242R3 | `C1230 R30` | session counter |

Other plates use generic barcodes that do not name a plate (18 plates, e.g.
`BPE00206740`, `Assay Plate_1_1`, `TARGET6` for the positive control plates IMT01–IMT09)
or spelling variants of the correct barcode (10 plates, e.g. `1230R4`, `C1262R2rep`).
These are harmless.

All 44 plates are listed in `workspace/metadata/data_notes.tsv` (category
`image_name_mismatch`), with the file name prefix, the number of images and the kind of
mismatch.

`load_data.csv` lists the actual file names, so CellProfiler finds every image as it is.
Segmentation masks are named after their plate as given by the folder.

### Unzipping

Run from inside `EU-OS_ECBL_CP/` (or any folder below it):

```bash
find . -path '*/images/images/*' -name '*.zip' -execdir unzip -oq {} \;
```

This extracts each zip into the plate folder it sits in, so all TIFFs of a plate end up directly in the plate folder.

> Do **not** use graphical extraction tools ("Extract here", "Extract all"). They
> usually create a subfolder per zip, which breaks the paths in `load_data`.

**Disk space:** the zips are compressed, so the extracted TIFFs need about 1.7× the
space of the downloaded zips. Keeping the zips after extraction needs about 2.7× in total.

### Channels

The channel is given by name in file names and metadata:
DNA, ER, AGP and Mito.

## load_data CSVs (running CellProfiler)

`load_data.csv` and `load_data_with_illum.csv` list one row per well and field, with
`FileName_*` / `PathName_*` columns per channel. `load_data_with_illum.csv` also
points to the illumination correction files.

- `FileName_Orig<Channel>` is the original microscope file name, as found inside the zips.
- `PathName_*` is **relative** and starts with `EU-OS_ECBL_CP/…`.

To use them:
1. Unzip as described above.
2. Run CellProfiler (or your script) from the folder that **contains**
   `EU-OS_ECBL_CP/`, so the relative paths resolve.

## Segmentations (annotations)

Segmentation masks are deposited as a separate annotation component with its own file
list (`IMTM_annotations.tsv`).

- One zip per well and object: `<Plate_Map_Name>_<Well>_<Object>.zip`,
  with objects **Nuclei**, **Cells** and **Skeleton**.
- Inside each zip, every mask is named after the field of its source image.
- The `source_image` column links each mask zip to the image zip of the same well in
  the channel the object was segmented from:

| Object | Source channel |
|---|---|
| Nuclei | DNA |
| Cells | ER |
| Skeleton | Mito |

**MIFA metadata**
- *Annotation overview:* Automated segmentations of nuclei, cells and the mitochondrial skeleton, created with CellProfiler.
- *Annotation method:* Automated segmentation in CellProfiler (seeded watershed; nuclei
  from the DNA channel, cells from the ER channel, mitochondrial skeleton from the Mito
  channel). No manual curation.
- *Annotation type:* segmentation_mask
- *Annotation coverage:* All imaged fields of all wells of all QC-passed plates, except the fields listed under missing_segmentation in data_notes.tsv.
- *Annotation confidence level:* Automated, not manually reviewed.

## Profiles

- **Single-cell profiles** (`analysis/…`): CellProfiler measurements, one CSV per well
  and compartment (`Image`, `Cells`, `Cytoplasm`, `Nuclei`).
- **Aggregated profiles** (`profiles/…`): one CSV per plate, one row per well.
- Aggregated and consensus profiles are also available in the European Chemical
  Biology Database (ECBD) `[TODO: link]`.

## Compound metadata

- `platemap/<Plate_Map_Name>.txt`: compound (EOS identifier) and concentration per well.
- `external_metadata.tsv`: per compound, the SMILES, InChI, InChIKey and ChEMBL ID.
- ChEMBL IDs from ChEMBL version 37 (May 2026)

**Conventions**
- Concentrations are in µM throughout.
- `not applicable`: no compound was added. This applies to vehicle control wells (EOS is `DMSO`) and to empty or untreated wells; SMILES, InChI, InChIKey and ChEMBL are then `not applicable`.
- Other controls carry the identifiers given in `external_metadata.tsv`.
- `not available`: one identifier is missing for a compound (e.g. no ChEMBL ID exists).
- SMILES are copied as provided, without re-canonicalisation.

## Quality control

Only plates that passed quality control are included. Per-plate QC heatmaps are in
`quality_control/…/quality_control.zip`.

## Data notes

`workspace/metadata/data_notes.tsv` lists discrepancies found while preparing the data, one row per plate and finding (columns: Plate_Map_Name, Batch, Category, Detail).

| Category | Meaning | Plates |
|---|---|---|
| image_name_mismatch | Image file names do not match the plate folder (kind in Detail). The folder name is correct. | 44 |
| mixed_image_names | Image file names of one plate start with more than one name. | 1 |
| missing_fields | Fields not acquired by the microscope. | 68 |
| missing_single_cell | Imaged fields without single-cell data. | 1 |
| missing_segmentation | Imaged fields without segmentation masks. | 1 |

Plates in this study component: 257.

**image_name_mismatch:** C1230_R4, C1231_R4, C1232_R3, C1232_R4, C1233_R3, C1233_R4, C1234_R4, C1235_R3, C1236_R1, C1236_R4, C1237_R1, C1237_R3, C1238_R3, C1239_R3, C1240_R2, C1240_R3, C1241_R2, C1241_R3, C1241_R4, C1242_R2, C1242_R3, C1244_R4, C1245_R1, C1248_R3, C1250_R2, C1251_R2, C1255_R1, C1256_R4, C1262_R2, C1262_R3, C1268_R3, C1277_R3, C1289_R3, C1290_R3, C1291_R3, IMT01_R1, IMT02_R1, IMT03_R1, IMT04_R1, IMT05_R1, IMT06_R1, IMT07_R1, IMT08_R1, IMT09_R1

**mixed_image_names:** C1241_R4

**missing_fields:** C1230_R2, C1232_R1, C1232_R2, C1232_R3, C1234_R1, C1235_R3, C1236_R2, C1237_R1, C1240_R1, C1240_R2, C1241_R1, C1241_R2, C1242_R3, C1243_R3, C1244_R1, C1246_R4, C1247_R2, C1247_R3, C1247_R4, C1248_R4, C1250_R3, C1251_R1, C1252_R3, C1252_R4, C1253_R1, C1253_R3, C1255_R1, C1255_R3, C1256_R2, C1256_R3, C1257_R2, C1258_R2, C1258_R4, C1259_R1, C1259_R4, C1260_R1, C1260_R4, C1261_R1, C1261_R2, C1263_R2, C1264_R2, C1264_R3, C1264_R4, C1268_R1, C1271_R2, C1271_R4, C1273_R4, C1275_R1, C1275_R4, C1276_R2, C1276_R3, C1276_R4, C1277_R3, C1278_R2, C1279_R4, C1280_R1, C1280_R4, C1281_R1, C1281_R2, C1281_R3, C1281_R4, C1282_R4, C1283_R3, C1287_R3, C1290_R1, C1291_R1, C1291_R2, IMT01_R1

**missing_single_cell:** C1241_R4

**missing_segmentation:** C1241_R4

**Remarks**
- Missing fields: 98 of about 888,000 fields in total, mostly one or two scattered fields
  per plate. C1275_R1 is the exception: 11 fields at the top-right plate corner
  (column 24, rows A–F, and A23) were not acquired.
- C1241_R4: the images of A01 field 1 and P24 field 9 are present and listed in
  `load_data.csv`, but have no segmentation masks or single-cell data. This plate also
  has mixed image file names. `[TODO: confirm the cause]`

## File lists

Each study component has two file lists (TSV):

- `<site>_manifest.tsv`: images, illumination correction, profiles, metadata, data notes
  and microscope files, with plate, well, channel and compound columns.
- `<site>_annotations.tsv`: segmentation zips with plate, well, `Channel` (source
  channel), `Object` and `source_image`. The annotation type (segmentation mask) is given
  in the submission metadata, not in the file list.

`multiple` in a column means the file covers several values (e.g. a plate-level file
covering many wells). `not applicable` means the column does not apply to that file.

