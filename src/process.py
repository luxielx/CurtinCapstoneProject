"""Spectrogram Processing Module - FFT based time-frequency transformation."""

import numpy as np
from scipy import signal
from pathlib import Path
import matplotlib.pyplot as plt

def generate_spectrogram(iq_chunk: np.ndarray, cfg: dict, chunk_idx: int, session_id: str, save_image: bool = False):
    """
    Convert IQ chunk to spectrogram using scipy.signal.spectrogram.
    Returns 2D power array (dB) and optionally saves .npy + PNG.
    """
    spec_dir = Path(cfg["spec_dir"])
    spec_dir.mkdir(parents=True, exist_ok=True)
    
    f, t, Sxx = signal.spectrogram(
        iq_chunk,
        fs=cfg["sample_rate_hz"],
        nperseg=cfg["nperseg"],
        noverlap=cfg["noverlap"],
        scaling='spectrum',
        mode='psd'
    )
    
    # Convert to dB
    Sxx_db = 10 * np.log10(Sxx + 1e-12)
    
    # Save .npy
    spec_path = spec_dir / f"{session_id}_spec_{chunk_idx:03d}.npy"
    np.save(spec_path, Sxx_db.astype(np.float32))
    
    if save_image:
        plt.figure(figsize=(10, 6))
        plt.pcolormesh(t, f / 1e3, Sxx_db, shading='gouraud', cmap='viridis')
        plt.ylabel('Frequency (kHz)')
        plt.xlabel('Time (s)')
        plt.title(f'Spectrogram - Chunk {chunk_idx} - {cfg["center_freq_hz"]/1e6:.3f} MHz')
        plt.colorbar(label='Power (dB)')
        plt.tight_layout()
        img_path = spec_dir / f"{session_id}_spec_{chunk_idx:03d}.png"
        plt.savefig(img_path, dpi=150, bbox_inches='tight')
        plt.close()
        return Sxx_db, str(spec_path), str(img_path)
    
    return Sxx_db, str(spec_path), None