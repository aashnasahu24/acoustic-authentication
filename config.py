"""
config.py — All tunable constants for acoustic-auth.
Change thresholds here; never hardcode them in core logic.
"""

# ── Audio capture ──────────────────────────────────────────────────────────────
SAMPLE_RATE     = 44100   # Hz — standard, supported by all hardware
RECORD_DURATION = 2.0     # seconds — enough ambient signal, short enough to feel instant
CHANNELS        = 1       # mono; stereo adds noise and no benefit for fingerprinting

# ── MFCC fingerprint ───────────────────────────────────────────────────────────
N_MFCC          = 40      # number of mel-frequency cepstral coefficients
N_FFT           = 2048    # FFT window size (~46ms at 44100Hz)
HOP_LENGTH      = 512     # overlap step — controls time resolution of spectrogram
N_MELS          = 128     # mel filterbank bands fed into MFCC

# ── Matching ───────────────────────────────────────────────────────────────────
SIMILARITY_THRESHOLD = 0.92   # cosine similarity floor for "same room" decision
                               # tune down to 0.88 for noisy environments
                               # tune up to 0.95 for high-security contexts

# ── Chirp challenge (Phase 2) ──────────────────────────────────────────────────
CHIRP_FREQ_START = 18_000   # Hz — near-ultrasonic, inaudible on most speakers
CHIRP_FREQ_END   = 20_000   # Hz
CHIRP_DURATION   = 0.5      # seconds
CHIRP_AMPLITUDE  = 0.6      # 0.0–1.0; keep below 0.8 to avoid distortion

# ── Network (WebSocket exchange channel) ──────────────────────────────────────
WS_HOST          = "0.0.0.0"
WS_PORT          = 8765
WS_TIMEOUT       = 30       # seconds to wait for peer connection

# ── Session ────────────────────────────────────────────────────────────────────
SESSION_TTL      = 10       # seconds — fingerprint expires; prevents replay attacks