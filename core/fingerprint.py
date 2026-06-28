"""
fingerprint.py — Converts raw audio into a stable, hashable fingerprint.

The pipeline:
  audio (PCM float32)
    → MFCC matrix (time × coefficients)
    → time-averaged vector (removes timing sensitivity)
    → L2-normalised (for cosine similarity)
    → SHA-256 hash (for exact comparison when needed)

Why MFCC:
  - Perceptual scale mirrors how sound energy clusters in real rooms
  - Captures room resonance, HVAC hum, ambient noise signature
  - Robust to small amplitude differences (mic gain variation)
  - Same technique used by Shazam (Haitsma & Kalker, 2002)

Why time-averaging:
  - Two simultaneous recordings won't be sample-perfectly aligned
  - Averaging over the time axis makes the fingerprint alignment-invariant
"""

import hashlib
import numpy as np
import librosa
from config import SAMPLE_RATE, N_MFCC, N_FFT, HOP_LENGTH, N_MELS


def extract(audio: np.ndarray) -> np.ndarray:
    """
    Extract a normalised MFCC fingerprint vector from raw audio.

    Parameters
    ----------
    audio : np.ndarray
        1-D float32 PCM array (output of recorder.record()).

    Returns
    -------
    np.ndarray
        1-D float64 vector of length N_MFCC, L2-normalised.
        This vector is what gets compared between two devices.
    """
    # Step 1: Compute MFCC matrix — shape (N_MFCC, time_frames)
    mfcc = librosa.feature.mfcc(
        y=audio,
        sr=SAMPLE_RATE,
        n_mfcc=N_MFCC,
        n_fft=N_FFT,
        hop_length=HOP_LENGTH,
        n_mels=N_MELS,
    )

    # Step 2: Time-average — collapse time dimension → shape (N_MFCC,)
    # This makes the fingerprint robust to slight start-time differences
    vector = np.mean(mfcc, axis=1)

    # Step 3: L2-normalise so cosine similarity = dot product (fast, stable)
    # Silence check on raw audio RMS (MFCC of silence is non-zero due to DC offset)
    rms = float(np.sqrt(np.mean(audio ** 2)))
    if rms < 1e-6:
        raise ValueError("Silent audio — cannot generate fingerprint. Check microphone.")

    norm = np.linalg.norm(vector)
    if norm == 0:
        raise ValueError("Silent audio — cannot generate fingerprint. Check microphone.")
    
    return vector / norm


def to_hash(vector: np.ndarray) -> str:
    """
    SHA-256 hash of the raw fingerprint bytes.

    Used for:
    - Logging / audit trails
    - Exact comparison when both devices are in identical conditions
    - Session token generation (hash + timestamp)

    NOTE: Two recordings in the same room will NOT produce the same hash.
    Use matcher.similarity() for real authentication decisions.
    """
    raw_bytes = vector.tobytes()
    return hashlib.sha256(raw_bytes).hexdigest()


def fingerprint(audio: np.ndarray) -> tuple[np.ndarray, str]:
    """
    Convenience wrapper — returns both the vector and its hash.

    Returns
    -------
    (vector, hex_hash) : (np.ndarray, str)
    """
    vec = extract(audio)
    return vec, to_hash(vec)