"""
prover.py — WebSocket client. Runs on the device requesting authentication.

Responsibilities:
  1. Connect to the verifier's WebSocket server
  2. Send HELLO and wait for HELLO ack (this is the "start recording" signal)
  3. Record audio (simultaneously with verifier — HELLO ack is the sync point)
  4. Extract fingerprint and send to verifier
  5. Receive and display RESULT
"""

import asyncio
import uuid
import websockets
from rich.console import Console

from core import recorder, fingerprint as fp
from network import protocol
from config import WS_PORT, WS_TIMEOUT

console = Console()


async def run(host: str):
    uri = f"ws://{host}:{WS_PORT}"
    session_id = str(uuid.uuid4())[:8]

    console.print(f"\n[bold magenta]Prover[/bold magenta] — session [yellow]{session_id}[/yellow]")
    console.print(f"  Connecting to verifier at [cyan]{uri}[/cyan]…")

    try:
        async with websockets.connect(uri) as ws:
            console.print("  ✓ Connected")

            # Step 1: Send HELLO
            await ws.send(protocol.make_hello(session_id))
            console.print("  → Sent HELLO")

            # Step 2: Wait for verifier HELLO ack — this is the sync signal
            raw = await asyncio.wait_for(ws.recv(), timeout=WS_TIMEOUT)
            msg = protocol.parse(raw)
            assert msg["type"] == "HELLO", "Unexpected response from verifier"
            console.print(f"  ← ACK from verifier [{msg['session_id']}]")

            # Step 3: Record audio (verifier starts recording at the same moment)
            console.print("  ● Recording ambient audio…")
            audio = recorder.record()
            console.print("  ✓ Capture complete")

            # Step 4: Extract fingerprint
            vector, hash_hex = fp.fingerprint(audio)
            console.print(f"  ✓ Fingerprint: [dim]{hash_hex[:16]}…[/dim]")

            # Step 5: Send fingerprint to verifier
            await ws.send(protocol.make_fingerprint(session_id, vector))
            console.print("  → Sent fingerprint")

            # Step 6: Receive result
            raw = await asyncio.wait_for(ws.recv(), timeout=WS_TIMEOUT)
            result = protocol.parse(raw)
            assert result["type"] == "RESULT"

            score = result["similarity"]
            if result["authenticated"]:
                console.print(f"\n  [bold green]✓ AUTHENTICATED[/bold green]  "
                              f"similarity={score:.4f}")
            else:
                console.print(f"\n  [bold red]✗ REJECTED[/bold red]  "
                              f"similarity={score:.4f}")

            return result

    except ConnectionRefusedError:
        console.print(f"  [red]✗ Could not connect to {uri}[/red]")
        console.print("  Make sure the verifier is running first.")
    except asyncio.TimeoutError:
        console.print("  [red]✗ Timeout waiting for verifier response[/red]")
    except Exception as e:
        console.print(f"  [red]✗ Error: {e}[/red]")