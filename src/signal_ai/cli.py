"""Command-line entry points for SignalAI."""

from __future__ import annotations

import argparse

from signal_ai.pipeline import run_daily_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(prog="signal-ai")
    parser.add_argument(
        "command",
        choices=["run-daily"],
        help="Command to run.",
    )
    args = parser.parse_args()

    if args.command == "run-daily":
        run_daily_pipeline()
