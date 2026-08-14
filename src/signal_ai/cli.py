"""Command-line entry points for SignalAI."""

from __future__ import annotations

import argparse

from signal_ai.pipeline import run_ingestion, run_llm_processing


def main() -> None:
    parser = argparse.ArgumentParser(prog="signal-ai")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser(
        "ingest-rss",
        help="Fetch configured RSS feeds and save new content items.",
    )
    process_parser = subparsers.add_parser(
        "process-recent",
        help="Analyze recent unprocessed content items with the LLM.",
    )
    process_parser.add_argument(
        "--hours",
        type=int,
        default=24,
        help="Only process items published within this many hours.",
    )
    process_parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Maximum number of items to process.",
    )

    args = parser.parse_args()

    if args.command == "ingest-rss":
        run_ingestion()
    elif args.command == "process-recent":
        run_llm_processing(hours=args.hours, limit=args.limit)
