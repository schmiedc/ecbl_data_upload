#!/bin/bash
#
#SBATCH --job-name=create_keyfile_MEDINA
#SBATCH --nodes=1
#SBATCH --output=/euopen/schmiedc/ecbl_data_upload/logs/%x_%j.out
#SBATCH --error=/euopen/schmiedc/ecbl_data_upload/logs/%x_%j.err

set -euo pipefail

base_path="${SLURM_SUBMIT_DIR}"
echo "Submit directory: $base_path"

env_path=/euopen/schmiedc/envs/ecbl-data-upload
echo "Python: $($env_path/bin/python --version)"

# Input folder read by the notebook
export MEDINA_INPUT=/euopen/screeningunit/Cellpainting/MEDINA
echo "Input: $MEDINA_INPUT"

# Output folder for the keyfile
export KEYFILE_OUTPUT=/euopen/schmiedc/ecbl_data_upload/keyfiles/
echo "Output: $KEYFILE_OUTPUT"

notebook="01_generate_key_file_MEDINA.ipynb"

$env_path/bin/jupyter nbconvert \
  --to notebook \
  --execute "$base_path/$notebook" \
  --output "${notebook%.ipynb}_executed_${SLURM_JOB_ID}.ipynb" \
  --output-dir "/euopen/schmiedc/ecbl_data_upload/logs" \
  --ExecutePreprocessor.timeout=-1