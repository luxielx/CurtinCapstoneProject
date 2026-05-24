#!/usr/bin/env python3
"""
Main entry point for SDR Doppler Satellite Signal Detection Pipeline.
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime
import numpy as np

from .config import load_config, ensure_dirs
from .capture import capture_chunks
from .process import generate_spectrogram
from .detect import detect_doppler
from .store import init_db, log_session, log_detection

def run_pipeline(args):
    cfg = load_config(args.config)
    
    # Override with CLI args if provided
    if args.input:
        cfg["input_file"] = args.input
    if args.output:
        cfg["output_dir"] = args.output
    if args.sample_rate:
        cfg["sample_rate_hz"] = args.sample_rate
    if args.center_freq:
        cfg["center_freq_hz"] = args.center_freq
    if args.snr_threshold_db is not None:
        cfg["snr_threshold_db"] = args.snr_threshold_db
    # ... (add more overrides as needed)
    
    ensure_dirs(cfg)
    init_db(cfg["db_path"])
    
    session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    print(f"\n=== Starting Session {session_id} ===")
    
    # 1. Capture / Load
    input_file = getattr(cfg, "input_file", None) or args.input
    chunks = capture_chunks(cfg, input_file=input_file, session_id=session_id)
    print(f"Captured/loaded {len(chunks)} chunks")
    
    # 2. Process each chunk to spectrogram
    spectrograms = []
    for i, chunk in enumerate(chunks):
        spec, spec_path, img_path = generate_spectrogram(
            chunk, cfg, i, session_id, save_image=args.save_image
        )
        spectrograms.append(spec)
        if i % 20 == 0:
            print(f"  Processed chunk {i}/{len(chunks)}")
    
    # 3. Doppler Detection
    detection_result, json_path = detect_doppler(
        spectrograms, cfg, session_id, save_image=args.save_image
    )
    print(f"Detection: {'SATELLITE' if detection_result['detection_result'] else 'NO SATELLITE'} "
          f"(confidence={detection_result['confidence_score']:.2f})")
    
    # 4. Selective Retention + DB logging
    iq_retained = 0
    iq_path = None
    if detection_result["detection_result"] == 1:
        # Retain first chunk as representative (or all chunks in real impl)
        raw_path = Path(cfg["raw_dir"]) / f"{session_id}_retained.npy"
        np.save(raw_path, chunks[0])  # simplified
        iq_retained = 1
        iq_path = str(raw_path)
        print(f"Raw IQ retained: {iq_path}")
    
    log_session(cfg, session_id, detection_result["detection_result"], iq_retained, iq_path)
    log_detection(cfg, session_id, detection_result)
    
    print(f"\nSession complete. Results saved to {cfg['output_dir']}")
    print(f"JSON: {json_path}")
    return detection_result

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SDR Doppler Satellite Detection Pipeline")
    parser.add_argument("--input", help="Path to .npy IQ file (synthetic or captured)")
    parser.add_argument("--output", default="data/results/", help="Output directory")
    parser.add_argument("--config", default="config.yaml", help="YAML config file")
    parser.add_argument("--sample-rate", type=int, default=240000)
    parser.add_argument("--center-freq", type=int, default=136800000)
    parser.add_argument("--snr-threshold-db", type=float, default=6.0)
    parser.add_argument("--min-valid-ratio", type=float, default=0.45)
    parser.add_argument("--min-drift-hz", type=float, default=1500)
    parser.add_argument("--max-smoothness-hz", type=float, default=8000)
    parser.add_argument("--save-image", action="store_true", help="Save PNG spectrograms")
    
    args = parser.parse_args()
    
    if not args.input:
        print("Error: --input is required (use synthetic sample or real capture)")
        print("Example: python src/main.py --input data/raw/sample.npy --save-image")
        sys.exit(1)
    
    run_pipeline(args)