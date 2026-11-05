#!/bin/bash
#
#SBATCH --job-name=stage_image_data_IMTM
#SBATCH --nodes=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=2-00:00:00
#SBATCH --output=/euopen/schmiedc/ECBL_upload_scripts/ecbl_data_upload/logs/%x_%j.out
#SBATCH --error=/euopen/schmiedc/ECBL_upload_scripts/ecbl_data_upload/logs/%x_%j.err

set -euo pipefail

base_path="${SLURM_SUBMIT_DIR}"
log_dir=/euopen/schmiedc/ECBL_upload_scripts/ecbl_data_upload/logs
echo "Submit directory: $base_path"

env_path=/euopen/schmiedc/envs/ecbl-data-upload
echo "Python: $($env_path/bin/python --version)"

# Paths come from the config next to the notebook
config="$base_path/IMTM_config.json"
echo "Config: $config"
cat "$config"

notebook="01_stage_image_data.ipynb"

$env_path/bin/jupyter nbconvert \
  --to notebook \
  --execute "$base_path/$notebook" \
  --output "${notebook%.ipynb}_executed_${SLURM_JOB_ID}.ipynb" \
  --output-dir "$log_dir" \
  --ExecutePreprocessor.timeout=-1
