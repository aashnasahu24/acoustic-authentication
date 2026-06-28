"""
protocol.py — Wire format for fingerprint exchange between two devices.

Both devices need to share their fingerprint vectors over a side-channel
(WebSocket here) to compare them. This module defines the message schema.

Why WebSocket over raw sockets:
  - Built-in framing — no manual byte-length headers
  - Works across NAT when both devices are on the same LAN
  - Easy to upgrade to WSS (TLS) for encrypted transport later

Message flow:
  Prover                          Verifier (server)
    │                                   │
    │──── HELLO { session_id } ────────▶│
    │                                   │
    │◀─── CHALLENGE { nonce } ──────────│  (Phase 2: nonce for chirp)
    │                                   │
    │──── FINGERPRINT { vector, ts } ──▶│
    │                                   │
    │◀─── RESULT { auth, score } ───────│
    │                                   │
"""

import json
import time
import base64
import numpy as np


def encode_vector(vec: np.ndarray) -> str:
    """Encode float64 numpy vector as base64 string for JSON transport."""
    return base64.b64encode(vec.astype(np.float64).tobytes()).decode()


def decode_vector(b64: str) -> np.ndarray:
    """Decode base64 string back to float64 numpy vector."""
    raw = base64.b64decode(b64)
    return np.frombuffer(raw, dtype=np.float64)


def make_hello(session_id: str) -> str:
    return json.dumps({"type": "HELLO", "session_id": session_id})


def make_fingerprint(session_id: str, vector: np.ndarray) -> str:
    return json.dumps({
        "type": "FINGERPRINT",
        "session_id": session_id,
        "vector": encode_vector(vector),
        "timestamp": time.time(),   # used to detect replay attacks
    })


def make_result(authenticated: bool, similarity: float, margin: float) -> str:
    return json.dumps({
        "type": "RESULT",
        "authenticated": authenticated,
        "similarity": similarity,
        "margin": margin,
    })


def parse(raw: str) -> dict:
    msg = json.loads(raw)
    if "vector" in msg:
        msg["vector"] = decode_vector(msg["vector"])
    return msg