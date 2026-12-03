#!/bin/bash
#
#SBATCH --job-name=02_stage_load_data
#SBATCH --nodes=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --time=12:00:00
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

site="${1:?usage: sbatch submit_02_stage_load_data.sh <SITE>}"

# Paths come from the config next to the notebook
config="$base_path/${site}_config.json"
echo "Site: $site"
echo "Config: $config"
cat "$config"
export STAGE_CONFIG="$config"                     # notebook reads this

notebook="02_stage_load_data.ipynb"

jupyter nbconvert \
  --to notebook \
  --execute "$base_path/$notebook" \
  --output "${notebook%.ipynb}_${site}_executed_${SLURM_JOB_ID}.ipynb" \
  --output-dir "$log_dir" \
  --ExecutePreprocessor.timeout=-1

# Run after notebook 01 has finished:
# sbatch --job-name=02_MEDINA submit_02_stage_load_data.sh MEDINA
#
# Or chained to a running 01 job (starts only if 01 succeeded):
# sbatch --job-name=02_MEDINA --dependency=afterok:<01_job_id> submit_02_stage_load_data.sh MEDINA