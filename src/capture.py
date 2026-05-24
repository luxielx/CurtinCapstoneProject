"""SDR Capture Module - supports synthetic data and RTL-SDR (when hardware available)."""

import numpy as np
from pathlib import Path
import time
from .config import ensure_dirs

try:
    from rtlsdr import RtlSdr
    RTLSDR_AVAILABLE = True
except ImportError:
    RTLSDR_AVAILABLE = False

def capture_chunks(cfg, input_file=None, session_id=None):
    """
    Capture or load IQ chunks.
    If input_file is provided, load from .npy (synthetic or previous capture).
    Otherwise attempt RTL-SDR (requires hardware + driver).
    """
    ensure_dirs(cfg)
    raw_dir = Path(cfg["raw_dir"])
    
    if input_file:
        # Load existing IQ file (synthetic or previous)
        iq_full = np.load(input_file)
        print(f"Loaded IQ from {input_file} ({len(iq_full):,} samples)")
        # Split into chunks of ~1 second
        samples_per_chunk = int(cfg["sample_rate_hz"] * 1.0)
        chunks = [iq_full[i:i+samples_per_chunk] for i in range(0, len(iq_full), samples_per_chunk)]
        return chunks[:cfg["num_chunks"]]
    
    if not RTLSDR_AVAILABLE:
        raise RuntimeError("pyrtlsdr not installed and no input_file provided. Use synthetic data.")
    
    # Real hardware path (commented for safety in this prototype)
    # sdr = RtlSdr()
    # sdr.sample_rate = cfg["sample_rate_hz"]
    # sdr.center_freq = cfg["center_freq_hz"]
    # if cfg["gain_db"] != "auto":
    #     sdr.gain = cfg["gain_db"]
    # else:
    #     sdr.gain = 'auto'
    #
    # chunks = []
    # for i in range(cfg["num_chunks"]):
    #     # Flush unstable initial samples
    #     _ = sdr.read_samples(1024)
    #     chunk = sdr.read_samples(samples_per_chunk)
    #     np.save(raw_dir / f"{session_id}_chunk_{i:03d}.npy", chunk)
    #     chunks.append(chunk)
    # sdr.close()
    # return chunks
    
    raise NotImplementedError("Real RTL-SDR capture requires hardware. Use --input with synthetic file.")