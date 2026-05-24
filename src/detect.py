"""Doppler Detection Module - Rule-based monotonic drift detection."""

import numpy as np
from scipy.ndimage import median_filter
from pathlib import Path
import json
from datetime import datetime

def detect_doppler(spectrograms: list, cfg: dict, session_id: str, save_image: bool = False):
    """
    Stack spectrograms, extract peak frequency trace, apply smoothing,
    and classify using monotonic drift + smoothness criteria.
    """
    if not spectrograms:
        return {"detection_result": 0, "confidence_score": 0.0, "notes": "No spectrograms provided"}
    
    # Stack vertically (time dimension)
    stacked = np.vstack(spectrograms)  # shape: (total_time_steps, n_freq_bins)
    
    # Frequency axis (kHz relative to center)
    n_freq = stacked.shape[1]
    freq_axis = np.linspace(-cfg["sample_rate_hz"]/2, cfg["sample_rate_hz"]/2, n_freq) / 1000.0
    
    # Extract strongest bin per time row
    peak_indices = np.argmax(stacked, axis=1)
    peak_freqs = freq_axis[peak_indices]
    
    # Median filter to remove noise spikes
    smoothed = median_filter(peak_freqs, size=5)
    
    # Calculate metrics
    total_drift = smoothed[-1] - smoothed[0]  # Hz (note: freq in kHz here, convert)
    total_drift_hz = total_drift * 1000
    
    # Smoothness (std of second differences)
    diff2 = np.diff(smoothed, n=2)
    smoothness = np.std(diff2) * 1000  # back to Hz
    
    # Valid signal ratio (above SNR threshold)
    snr_mask = np.max(stacked, axis=1) > cfg["snr_threshold_db"]
    valid_ratio = np.mean(snr_mask)
    
    # Decision logic (conservative)
    is_doppler = (
        abs(total_drift_hz) > cfg["min_drift_hz"] and
        valid_ratio > cfg["min_valid_ratio"] and
        smoothness < cfg["max_smoothness_hz"]
    )
    
    confidence = min(1.0, (abs(total_drift_hz) / 5000.0) * (valid_ratio / 0.5) * (1 - smoothness / 10000.0))
    confidence = max(0.0, min(1.0, confidence))
    
    result = {
        "session_id": session_id,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "detection_result": 1 if is_doppler else 0,
        "confidence_score": round(confidence, 3),
        "valid_signal_ratio": round(valid_ratio, 3),
        "frequency_drift_hz": round(total_drift_hz, 1),
        "smoothness_score": round(smoothness, 1),
        "notes": "Monotonic Doppler drift detected" if is_doppler else "No clear satellite signature"
    }
    
    # Save JSON
    output_dir = Path(cfg["output_dir"])
    json_path = output_dir / f"{session_id}_result.json"
    with open(json_path, "w") as f:
        json.dump(result, f, indent=2)
    
    # Optional full spectrogram image for review
    if save_image:
        import matplotlib.pyplot as plt
        plt.figure(figsize=(12, 7))
        plt.imshow(stacked.T, aspect='auto', cmap='viridis', origin='lower')
        plt.plot(peak_indices, 'r-', linewidth=1.5, label='Peak trace')
        plt.plot(np.arange(len(smoothed)), (smoothed - freq_axis[0]) / (freq_axis[1]-freq_axis[0]) * n_freq, 'w--', linewidth=2, label='Smoothed')
        plt.title(f"Detection Result: {'SATELLITE' if is_doppler else 'NO SATELLITE'} (conf={confidence:.2f})")
        plt.legend()
        plt.tight_layout()
        plt.savefig(output_dir / f"{session_id}_full_spectrogram.png", dpi=150)
        plt.close()
    
    return result, str(json_path)