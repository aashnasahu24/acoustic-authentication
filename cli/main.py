"""
main.py — CLI entry point for acoustic-auth.

Usage:
  python -m cli.main verifier               # listen for incoming provers
  python -m cli.main prover --host 192.168.1.5   # connect to a verifier
  python -m cli.main local-test             # run both roles on one machine (dev)
  python -m cli.main devices                # list audio devices
"""

import asyncio
import click
from rich.console import Console
from rich.panel import Panel

console = Console()

BANNER = """
[bold cyan]Acoustic Authentication[/bold cyan]
[dim]Co-presence proof via ambient sound fingerprinting[/dim]
"""


@click.group()
def cli():
    console.print(Panel(BANNER.strip(), expand=False, border_style="cyan"))


@cli.command()
def verifier():
    """Start the verifier (server). Run this first on the authenticating device."""
    from network.verifier import run
    asyncio.run(run())


@cli.command()
@click.option("--host", default="127.0.0.1", show_default=True,
              help="IP address of the verifier device.")
def prover(host):
    """Connect to a verifier and prove co-presence."""
    from network.prover import run
    asyncio.run(run(host))


@cli.command("local-test")
def local_test():
    """
    Dev shortcut: run verifier + prover on this single machine.
    Both roles record at the same time — should always authenticate
    since they capture identical audio.
    """
    import threading
    import time
    from network.verifier import run as verifier_run
    from network.prover import run as prover_run

    console.print("[yellow]Running local self-test (both roles on one machine)[/yellow]\n")

    # Start verifier in a background thread
    def _run_verifier():
        asyncio.run(verifier_run())

    t = threading.Thread(target=_run_verifier, daemon=True)
    t.start()

    time.sleep(0.5)   # give the server a moment to bind

    # Run prover in foreground
    asyncio.run(prover_run("127.0.0.1"))


@cli.command()
def devices():
    """List all available audio input/output devices."""
    from core.recorder import list_devices
    list_devices()


if __name__ == "__main__":
    cli()