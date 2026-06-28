"""
chirp.py — Ultrasonic challenge generation (Phase 2 hardening).

A chirp is a sine wave whose frequency sweeps from f_start to f_end
over a fixed duration. It's used as a challenge signal:

  Verifier plays chirp → Prover must record it → proves both are listening
  in the same physical space at the same time.

Why a chirp (not a pure tone):
  - Spread-spectrum; harder to synthesise or replay convincingly
  - Carries more information (start freq, end freq, duration) for verification
  - 18–20 kHz range is near-ultrasonic: inaudible to most adults,
    reproducible on modern phone speakers, detectable on phone mics

Phase 1 doesn't use chirps — ambient fingerprinting is enough for the demo.
This module is wired in at Phase 2.
"""

import numpy as np
from scipy.signal import chirp as scipy_chirp
from config import (
    SAMPLE_RATE, CHIRP_FREQ_START, CHIRP_FREQ_END,
    CHIRP_DURATION, CHIRP_AMPLITUDE
)


def generate(
    nonce: bytes | None = None,
    freq_start: float = CHIRP_FREQ_START,
    freq_end: float = CHIRP_FREQ_END,
    duration: float = CHIRP_DURATION,
) -> np.ndarray:
    """
    Generate a linear frequency chirp, optionally seeded by a nonce.

    When a nonce is provided, the frequency range is slightly offset by the
    nonce value — this binds the chirp to the session, making replays invalid.

    Parameters
    ----------
    nonce : bytes, optional
        Session nonce from the verifier. Used to perturb chirp frequency.

    Returns
    -------
    np.ndarray
        Float32 audio array of length int(SAMPLE_RATE * duration).
    """
    if nonce is not None:
        # Map nonce bytes → small frequency offset (±200 Hz)
        offset = (int.from_bytes(nonce[:2], "big") / 65535) * 400 - 200
        freq_start = freq_start + offset
        freq_end = freq_end + offset

    t = np.linspace(0, duration, int(SAMPLE_RATE * duration), endpoint=False)
    signal = scipy_chirp(t, f0=freq_start, f1=freq_end, t1=duration, method="linear")

    return (signal * CHIRP_AMPLITUDE).astype(np.float32)


def detect(audio: np.ndarray, freq_start: float = CHIRP_FREQ_START,
           freq_end: float = CHIRP_FREQ_END) -> bool:
    """
    Detect whether a recorded chirp is present in audio.

    Uses spectrogram energy concentration in the expected frequency band.
    Returns True if chirp energy significantly exceeds background.
    """
    import librosa
    spectrogram = np.abs(librosa.stft(audio))
    freqs = librosa.fft_frequencies(sr=SAMPLE_RATE)

    # Mask frequencies in chirp band
    band_mask = (freqs >= freq_start) & (freqs <= freq_end)
    chirp_energy = spectrogram[band_mask].mean()
    total_energy = spectrogram.mean()

    # Chirp band should have at least 3× background energy if present
    return float(chirp_energy / (total_energy + 1e-9)) > 3.0