# ECBL data upload

Notebooks and scripts that stage the EU-OPENSCREEN ECBL Cell Painting data for upload to the BioImage Archive (BIA).

Each imaging site (IMTM, MEDINA, USC, FMP) is one study component. The workflow copies the original microscope images unchanged, organises them together with the analysis outputs in a Cell Painting Gallery compatible folder structure, and generates the BIA file manifest and annotations.

## Data requirements

### Cell Painting Gallery structure

The folder structure follows the [Cell Painting Gallery data structure](https://broadinstitute.github.io/cellpainting-gallery/data_structure.html), so the data can be used with existing Cell Painting tools and compared with other Gallery datasets:

- `images/` holds the original images per batch, with the illumination correction files in `illum/`
- `workspace/` holds everything else: `load_data_csv`, `metadata` (platemaps, `barcode_platemap.csv`, `external_metadata.tsv`), `profiles`, `analysis` and `quality_control`
- Batch names follow `YYYY_MM_DD_Batch<N>_<cell type>`, plate folders use the `Plate_Map_Name`, wells are zero-padded (`A01`)

Adaptations for the BIA:

- Images stay unchanged, but are zipped per well and channel (`<Plate_Map_Name>_<well>_<channel>.zip`) to keep the file count manageable
- Segmentation masks are zipped per well and object (Nuclei, Cells, Skeleton)
- File and folder names only use `A-Z a-z 0-9 !-_.*'()` and space

### BIA file manifest

The upload is described by two file lists per study component, following the [BIA file list specification](https://www.ebi.ac.uk/bioimage-archive/help-file-list/):

- `<SITE>_manifest.tsv`: every file in the upload except segmentations, with `Data_Type`, plate, replicate, batch, well, channel, feature compartment, compound identifiers (EOS, SMILES, InChI, InChIKey, ChEMBL), concentration and the linked platemap
- `<SITE>_annotations.tsv`: the segmentation zips, each linked to its source image zip (Nuclei → DNA, Cells → ER, Skeleton → Mito)

Rules:

- Tab-separated, first column `Files`, paths relative to the upload root (`EU-OS_ECBL_CP/`) with forward slashes
- One file per row, no empty cells: `not applicable` where a column does not apply, `not available` where a compound identifier is missing, `multiple` for files covering several values
- DMSO wells have no structure identifiers (`not applicable`)
- Rows are generated from the files on disk; notebook 04 checks that every file is listed, every listed file exists, and that platemap and source image links resolve

## Repository structure

```
01a_keyfile_IMTM/     site-specific: keyfile, QC merge and annotations for IMTM
01b_keyfile_MEDINA/   site-specific: the same for MEDINA
02_stage_data/        generic staging, the same for all sites
```

### 1. Keyfile and annotations (per site)

| Notebook | What it does |
|---|---|
| `01_generate_key_file_<SITE>.ipynb` | Reads the raw data folders and writes the keyfile: one row per acquisition with plate, replicate, batch date, imaging time, aggregated profile and size |
| `02_merge_QC_verify.ipynb` | Merges the keyfile with the QC results, checks that all planned plates passed, assigns batch names and writes the keyfile with passed plates only |
| `03_generate_annotations.ipynb` | Builds the platemaps (compounds, controls, concentrations, randomised well positions per replicate) and `external_metadata.tsv` |

The keyfile is the central input for all following steps.

### 2. Staging (all sites)

| Notebook | What it does |
|---|---|
| `01_stage_image_data.ipynb` | Zips the original images per well and channel, copies illumination files and microscope metadata, writes the platemaps and `barcode_platemap.csv` |
| `02_stage_load_data.ipynb` | Writes `load_data.csv` and `load_data_with_illum.csv` per plate from the staged image zips |
| `03_stage_intermediate_files.ipynb` | Stages quality control, aggregated profiles, segmentation masks and single-cell profiles (one plate per SLURM array task) |
| `04_generate_manifest_checker.ipynb` | Generates the file manifest and the annotations manifest, checks them against the files on disk and writes the data notes |

Site-specific rules (image file names, segmentation objects) are in `sites.py`. `data_notes.py` collects discrepancies found during staging; notebook 04 assembles them into `data_notes.tsv`.

## Output structure

```
EU-OS_ECBL_CP/
└── <SITE>/
    ├── README.md
    ├── <SITE>_manifest.tsv
    ├── <SITE>_annotations.tsv
    ├── images/
    │   └── <batch_name>/
    │       ├── illum/
    │       └── images/
    └── workspace/
        ├── analysis/
        ├── load_data_csv/
        ├── metadata/
        ├── profiles/
        └── quality_control/
```

## Configuration

Each site has a config file in `02_stage_data/`, `<SITE>_config.json`, with the input, keyfile, annotation and output paths. The notebooks read the config named in the environment variable `STAGE_CONFIG` (default: `IMTM_config.json`).

## Running on the cluster

Each notebook has a SLURM submit script. Run the steps in order, one site at a time, from the folder that contains the notebook:

```bash
cd 02_stage_data
sbatch --job-name=04_IMTM submit_04_generate_manifest_checker.sh IMTM
```

The executed notebooks and the SLURM logs are written to the log folder set in the submit scripts.

## Requirements

Python 3 with pandas, numpy, openpyxl, duckdb and Jupyter (`nbconvert`).

## License

Code: BSD 3-Clause License, see LICENSE. The data itself is published under CC BY 4.0 in the BioImage Archive.

## Use of AI

Parts of this workflow were generated and improved with Claude (Anthropic). The requirements were defined and drafted by hand in discussion with the BIA and Cell Painting Gallery teams. The results were checked manually on test data for correctness and consistency with the requirements, and are checked automatically against the files on disk by notebook 04.
