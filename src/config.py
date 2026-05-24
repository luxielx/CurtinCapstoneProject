"""Default configuration and path helpers."""

import os
from pathlib import Path
import yaml

PROJECT_ROOT = Path(__file__).parent.parent

DEFAULTS = {
    "center_freq_hz": 136800000,
    "sample_rate_hz": 240000,
    "gain_db": "auto",
    "num_chunks": 100,
    "nperseg": 1024,
    "noverlap": 512,
    "snr_threshold_db": 6.0,
    "min_valid_ratio": 0.45,
    "min_drift_hz": 1500,
    "max_smoothness_hz": 8000,
    "output_dir": str(PROJECT_ROOT / "data/results"),
    "raw_dir": str(PROJECT_ROOT / "data/raw"),
    "spec_dir": str(PROJECT_ROOT / "data/spectrograms"),
    "db_path": str(PROJECT_ROOT / "data/results/captures.sqlite3"),
}

def load_config(config_path: str = None):
    """Load configuration from YAML or return defaults."""
    cfg = DEFAULTS.copy()
    if config_path and os.path.exists(config_path):
        with open(config_path, "r") as f:
            user_cfg = yaml.safe_load(f) or {}
            cfg.update(user_cfg)
    return cfg

def ensure_dirs(cfg):
    """Create required output directories."""
    for key in ["output_dir", "raw_dir", "spec_dir"]:
        Path(cfg[key]).mkdir(parents=True, exist_ok=True)
    Path(cfg["db_path"]).parent.mkdir(parents=True, exist_ok=True)