# acoustic-auth

**Acoustic Authentication** — prove two devices are in the same room using ambient sound.  
No internet. No pairing ritual. No pre-shared secret.

## Quickstart

```bash
# 1. Install
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. Self-test (both roles on one machine)
python -m cli.main local-test

# 3. Two-machine test
# Machine A (verifier):
python -m cli.main verifier

# Machine B (prover, replace IP):
python -m cli.main prover --host 192.168.1.5

# 4. Run unit tests (no microphone needed)
python -m pytest tests/ -v
```

## Project Structure

```
acoustic-auth/
├── config.py          ← all tunable constants (thresholds, frequencies, timeouts)
├── core/
│   ├── recorder.py    ← audio capture (sounddevice)
│   ├── fingerprint.py ← MFCC extraction + SHA-256 hash
│   ├── matcher.py     ← cosine similarity + auth decision
│   └── chirp.py       ← ultrasonic challenge generation (Phase 2)
├── network/
│   ├── protocol.py    ← JSON wire format, vector encoding
│   ├── verifier.py    ← WebSocket server (authenticating device)
│   └── prover.py      ← WebSocket client (device proving presence)
├── cli/
│   └── main.py        ← Click CLI entry point
└── tests/             ← pytest unit tests (no hardware required)
```