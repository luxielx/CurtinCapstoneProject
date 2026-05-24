#!/usr/bin/env python3
"""Simple config-driven orchestrator for scheduled runs."""

import argparse
import subprocess
import sys
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config.yaml")
    args = parser.parse_args()
    
    # For now just call main.py with config
    cmd = [sys.executable, "src/main.py", "--config", args.config, "--input", "data/raw/sample.npy", "--save-image"]
    print("Running pipeline with config:", args.config)
    subprocess.run(cmd, check=True)

if __name__ == "__main__":
    main()