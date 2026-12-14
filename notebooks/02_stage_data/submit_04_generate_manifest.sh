#!/bin/bash
#
#SBATCH --job-name=04_manifest
#SBATCH --nodes=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=1-00:00:00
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

site="${1:?usage: sbatch submit_04_generate_manifest_checker.sh <SITE>}"

# Paths come from the config next to the notebook
config="$base_path/${site}_config.json"
echo "Site: $site"
echo "Config: $config"
cat "$config"
export STAGE_CONFIG="$config"                     # notebook reads this

notebook="04_generate_manifest_checker.ipynb"

jupyter nbconvert \
  --to notebook \
  --execute "$base_path/$notebook" \
  --output "${notebook%.ipynb}_${site}_executed_${SLURM_JOB_ID}.ipynb" \
  --output-dir "$log_dir" \
  --ExecutePreprocessor.timeout=-1

# NOTE: First create a README.md in the main folder of the site then run job
# sbatch --job-name=04_IMTM   submit_04_generate_manifest.sh IMTM
# sbatch --job-name=04_MEDINA submit_04_generate_manifest.sh MEDINA