#!/usr/bin/env python3
"""
Generate synthetic IQ data with embedded Doppler drift signature
for testing the pipeline without RTL-SDR hardware.
"""

import numpy as np
import os
from datetime import datetime

def generate_synthetic_doppler_iq(
    duration_s: float = 100.0,
    sample_rate: int = 240000,
    center_freq: float = 136800000,
    snr_db: float = 12.0,
    drift_rate_hz_per_s: float = -2500.0,  # Typical LEO Doppler drift
    output_path: str = "data/raw/sample.npy"
):
    """
    Generate complex IQ samples containing a synthetic satellite pass
    with realistic Doppler frequency drift.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    n_samples = int(duration_s * sample_rate)
    t = np.arange(n_samples) / sample_rate
    
    # Base signal frequency (relative to center)
    f0 = 0.0  # at center_freq
    
    # Linear frequency drift (monotonic Doppler segment)
    # For a real pass this would be part of an S-curve; here we simulate a visible segment
    instantaneous_freq = f0 + drift_rate_hz_per_s * t
    
    # Add some realistic phase noise and amplitude variation
    phase_noise = np.cumsum(np.random.normal(0, 0.02, n_samples))  # slow phase wander
    signal = np.exp(1j * (2 * np.pi * instantaneous_freq * t + phase_noise))
    
    # Add noise
    noise_power = 10 ** (-snr_db / 10)
    noise = (np.random.normal(0, np.sqrt(noise_power / 2), n_samples) +
             1j * np.random.normal(0, np.sqrt(noise_power / 2), n_samples))
    
    iq = signal + noise
    
    # Normalize to typical RTL-SDR range
    iq = iq / np.max(np.abs(iq)) * 0.8
    
    np.save(output_path, iq.astype(np.complex64))
    
    print(f"Generated synthetic Doppler IQ sample:")
    print(f"  Duration: {duration_s:.1f} s")
    print(f"  Samples: {n_samples:,}")
    print(f"  Drift rate: {drift_rate_hz_per_s:.0f} Hz/s")
    print(f"  SNR: {snr_db:.1f} dB")
    print(f"  Saved to: {output_path}")
    
    return output_path

if __name__ == "__main__":
    generate_synthetic_doppler_iq(
        duration_s=100.0,
        drift_rate_hz_per_s=-2500.0,  # descending pass segment
        output_path="data/raw/sample.npy"
    )