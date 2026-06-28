"""
recorder.py — Captures a short audio sample from the default microphone.

Why sounddevice over PyAudio:
  - Pure Python, no PortAudio header files needed on Linux/macOS
  - Clean numpy array output (no byte unpacking)
  - Better cross-platform device enumeration
"""

import numpy as np
import sounddevice as sd
from config import SAMPLE_RATE, RECORD_DURATION, CHANNELS


def record(duration: float = RECORD_DURATION) -> np.ndarray:
    """
    Record `duration` seconds of mono audio from the default microphone.

    Returns
    -------
    np.ndarray
        Float32 array of shape (num_samples,), values in [-1.0, 1.0].
    """
    num_samples = int(SAMPLE_RATE * duration)

    audio = sd.rec(
        frames=num_samples,
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="float32",
        blocking=True,   # wait until recording is complete before returning
    )
    # sd.rec returns shape (num_samples, channels) — squeeze to 1-D
    return audio.squeeze()


def list_devices() -> None:
    """Print all available audio input/output devices. Useful for debugging."""
    print(sd.query_devices())