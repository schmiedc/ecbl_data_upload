from pathlib import Path
from functools import lru_cache
import os
from dotenv import load_dotenv

load_dotenv()

def project_root() -> Path:
    return Path(__file__).resolve().parents[2]

@lru_cache(maxsize=1)
def data_root() -> Path:
    p = os.getenv("DATA_ROOT")
    
    if not p:
        raise RuntimeError("DATA_ROOT not set in .env")
    return Path(p).expanduser()

output_root = project_root() / "outputs"
output_root.mkdir(exist_ok=True)
