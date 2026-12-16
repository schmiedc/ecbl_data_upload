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
| Study components | MEDINA  |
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
└── <site>/                                   e.g. MEDINA
    ├── images/
    │   └── <batch>/                          e.g. 2024_07_17_Batch1_HepG2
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
- `Assay_Plate_Barcode`: plate barcode plus acquisition date, e.g. `C1011R1_240717`
- `Plate_Map_Name`: plate and replicate, e.g. `C1011_R1`
- `barcode_platemap.csv` links the two.

## Images

To keep the number of files manageable, the original TIFF images are packaged into
**one zip per well and channel**, e.g. `C1011_R1_A01_DNA.zip`.

- The zips are **flat** (no folders inside) and contain the **original TIFF files,
  byte-for-byte unchanged**, under their original microscope file names.
- Compression is lossless (Deflate). Each file carries a CRC-32 checksum that is
  verified on extraction.
- Each zip contains all imaged fields of that well for that channel. The number of
  fields per well can vary; `load_data.csv` lists the fields of each well.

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
list (`MEDINA_annotations.tsv`).

- One zip per well and object: `<Plate_Map_Name>_<Well>_<Object>.zip`,
  with objects **Nuclei**, **Cells** and **Skeleton**.
- Inside each zip, every mask is named after the field of its source image, e.g.
  `C1011R1_A01_f01p01--Objects_Cells.png` belongs to the images
  `<row and column prefix>f01p01-<suffix>.tif`.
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
- Vehicle control wells (DMSO): EOS is `DMSO`.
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
| image_name_mismatch | Image file names do not match the plate folder (kind in Detail). The folder name is correct. | 0 |
| mixed_image_names | Image file names of one plate start with more than one name. | 0 |
| missing_fields | Fields not acquired by the microscope. | 0 |
| missing_single_cell | Imaged fields without single-cell data. | 20 |
| missing_segmentation | Imaged fields without segmentation masks. | 20 |

Plates in this study component: 297.

**missing_single_cell:** C1012_R1, C1013_R3, C1014_R1, C1026_R1, C1027_R1, C1031_R1, C1031_R3, C1040_R3, C1046_R3, C1048_R1, C1050_R2, C1052_R4, C1055_R1, C1061_R1, C1064_R4, C1067_R4, C1072_R2, C1075_R2, C1076_R1, C1078_R2

**missing_segmentation:** C1012_R1, C1013_R3, C1014_R1, C1026_R1, C1027_R1, C1031_R1, C1031_R3, C1040_R3, C1046_R3, C1048_R1, C1050_R2, C1052_R4, C1055_R1, C1061_R1, C1064_R4, C1067_R4, C1072_R2, C1075_R2, C1076_R1, C1078_R2

## File lists

Each study component has two file lists (TSV):

- `<site>_manifest.tsv`: images, illumination correction, profiles, metadata, data notes
  and microscope files, with plate, well, channel and compound columns.
- `<site>_annotations.tsv`: segmentation zips with plate, well, `Channel` (source
  channel), `Object` and `source_image`. The annotation type (segmentation mask) is given
  in the submission metadata, not in the file list.

`multiple` in a column means the file covers several values (e.g. a plate-level file
covering many wells). `not applicable` means the column does not apply to that file.

