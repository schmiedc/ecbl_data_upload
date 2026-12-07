#!/bin/bash
#
#SBATCH --job-name=01_stage_image_data
#SBATCH --nodes=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=6-00:00:00
#SBATCH --output=/euopen/schmiedc/ecbl_data_upload/logs/%x_%j.out
#SBATCH --error=/euopen/schmiedc/ecbl_data_upload/logs/%x_%j.err

set -euo pipefail

base_path="${SLURM_SUBMIT_DIR}"
log_dir=/euopen/schmiedc/ecbl_data_upload/logs
cd "$base_path"                                   # notebooks read the config from the working directory
echo "Submit directory: $base_path"

env_path=/euopen/schmiedc/envs/ecbl-data-upload
export PATH="$env_path/bin:$PATH"                 # kernel uses the environment's Python
echo "Python: $(python --version)"

site="${1:?usage: sbatch submit_01_stage_image_data.sh <SITE>}"

# Paths come from the config next to the notebook
config="$base_path/${site}_config.json"
echo "Site: $site"
echo "Config: $config"
cat "$config"
export STAGE_CONFIG="$config"                     # notebook reads this

notebook="01_stage_image_data.ipynb"

jupyter nbconvert \
  --to notebook \
  --execute "$base_path/$notebook" \
  --output "${notebook%.ipynb}_${site}_executed_${SLURM_JOB_ID}.ipynb" \
  --output-dir "$log_dir" \
  --ExecutePreprocessor.timeout=-1

# sbatch --job-name=01_IMTM   submit_01_stage_image_data.sh IMTM
# sbatch --job-name=01_MEDINA submit_01_stage_image_data.sh MEDINA