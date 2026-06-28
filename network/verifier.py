"""
verifier.py — WebSocket server. Runs on the device that initiates the auth check.

Responsibilities:
  1. Listen for an incoming prover connection
  2. Record ambient audio at the same time the prover does
  3. Receive the prover's fingerprint vector
  4. Compare using matcher.decide()
  5. Send RESULT back to the prover
"""

import asyncio
import time
import uuid
import websockets
from rich.console import Console

from core import recorder, fingerprint as fp, matcher
from network import protocol
from config import WS_HOST, WS_PORT, WS_TIMEOUT, SESSION_TTL

console = Console()


async def _handle(websocket):
    session_id = str(uuid.uuid4())[:8]
    console.print(f"\n[bold cyan]Verifier[/bold cyan] — session [yellow]{session_id}[/yellow]")

    try:
        # Step 1: Wait for HELLO from prover
        raw = await asyncio.wait_for(websocket.recv(), timeout=WS_TIMEOUT)
        msg = protocol.parse(raw)
        assert msg["type"] == "HELLO", f"Expected HELLO, got {msg['type']}"
        console.print(f"  ← HELLO from prover [{msg['session_id']}]")

        # Step 2: Start recording immediately (prover does the same on HELLO ack)
        await websocket.send(protocol.make_hello(session_id))   # ack = start signal
        console.print("  ● Recording ambient audio…")
        audio = recorder.record()
        console.print("  ✓ Capture complete")

        # Step 3: Extract own fingerprint
        my_vector, my_hash = fp.fingerprint(audio)
        console.print(f"  ✓ Fingerprint: [dim]{my_hash[:16]}…[/dim]")

        # Step 4: Receive prover's fingerprint
        raw = await asyncio.wait_for(websocket.recv(), timeout=WS_TIMEOUT)
        msg = protocol.parse(raw)
        assert msg["type"] == "FINGERPRINT"

        # Replay attack check — reject fingerprints older than SESSION_TTL
        age = time.time() - msg["timestamp"]
        if age > SESSION_TTL:
            console.print(f"  [red]✗ Fingerprint expired ({age:.1f}s old)[/red]")
            await websocket.send(protocol.make_result(False, 0.0, 0.0))
            return

        prover_vector = msg["vector"]
        console.print("  ← Received prover fingerprint")

        # Step 5: Compare and send result
        result = matcher.decide(my_vector, prover_vector)
        await websocket.send(protocol.make_result(**result))

        # Display result
        score = result["similarity"]
        if result["authenticated"]:
            console.print(f"\n  [bold green]✓ AUTHENTICATED[/bold green]  similarity={score:.4f}")
        else:
            console.print(f"\n  [bold red]✗ REJECTED[/bold red]  similarity={score:.4f}  "
                          f"(threshold={result['threshold']})")

    except asyncio.TimeoutError:
        console.print("  [red]✗ Timeout — prover did not connect in time[/red]")
    except Exception as e:
        console.print(f"  [red]✗ Error: {e}[/red]")


async def run():
    console.print(f"[bold]Verifier[/bold] listening on [cyan]ws://{WS_HOST}:{WS_PORT}[/cyan]")
    console.print("Waiting for prover to connect…\n")
    async with websockets.serve(_handle, WS_HOST, WS_PORT):
        await asyncio.Future()   # run forever