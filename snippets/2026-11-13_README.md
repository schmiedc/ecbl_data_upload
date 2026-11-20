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
| Study components (sites) | IMTM `[TODO: MEDINA, USC, FMP when added]` |
| Plate format | 384-well |
| Channels | DNA, ER, AGP, Mito (no RNA channel) |
| Accession | `[TODO: BioImage Archive accession]` |
| Related data | `[TODO: ECBD accession for aggregated / consensus profiles]` |
| Licence | `[TODO]` |
| Citation | `[TODO]` |
| Contact | `[TODO]` |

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

### Unzipping

Run from inside `EU-OS_ECBL_CP/` (or any folder below it):

```bash
find . -name '*.zip' -execdir unzip -oq {} \;
```

This extracts every zip into its own folder, so all TIFFs of a plate end up directly
in the plate folder.

> Do **not** use graphical extraction tools ("Extract here", "Extract all"). They
> usually create a subfolder per zip, which breaks the paths in `load_data`.

**Disk space:** the zips are compressed, so the extracted TIFFs need about 1.7× the
space of the downloaded zips. Keeping the zips after extraction needs about 2.7× in total.

### Channels

The channel is given by name in file names and metadata, never by index:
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
- Inside each zip, every mask is named after the field of its source image, e.g.
  `C1230R2_A01_T0001F001--Objects_Cells.png` belongs to the images
  `C1230R2_A01_T0001F001…tif`.
- The `source_image` column links each mask zip to the image zip of the same well in
  the channel the object was segmented from:

| Object | Source channel |
|---|---|
| Nuclei | DNA |
| Cells | ER |
| Skeleton | Mito |

**MIFA metadata**
- *Annotation overview:* Automated segmentations of nuclei, cells and the mitochondrial
  skeleton for all fields of all wells, created with CellProfiler.
- *Annotation method:* Automated segmentation in CellProfiler (seeded watershed; nuclei
  from the DNA channel, cells from the ER channel, mitochondrial skeleton from the Mito
  channel). No manual curation.
- *Annotation type:* segmentation_mask
- *Annotation coverage:* All imaged fields of all wells of all QC-passed plates.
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

**Conventions**
- Concentrations are in µM throughout.
- Controls (e.g. DMSO) carry their real identifiers.
- `not applicable`: empty or untreated well.
- `not available`: one identifier is missing for a compound (e.g. no ChEMBL ID exists).
- SMILES are copied as provided, without re-canonicalisation.

## Quality control

Only plates that passed quality control are included. Per-plate QC heatmaps are in
`quality_control/…/quality_control.zip`.

## File lists

Each study component has two file lists (TSV):

- `<site>_manifest.tsv`: images, illumination correction, profiles, metadata and
  microscope files, with plate, well, channel and compound columns.
- `<site>_annotations.tsv`: segmentation zips with `Object`, `annotation_type` and
  `source_image`.

`multiple` in a column means the file covers several values (e.g. a plate-level file
covering many wells). `not applicable` means the column does not apply to that file.
