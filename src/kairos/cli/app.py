from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from kairos import __version__
from kairos.cli.commands.doctor import doctor_report
from kairos.cli.commands.generate import SUPPORTED_ARTIFACTS, generate_artifact
from kairos.cli.commands.new import create_project
from kairos.cli.commands.run import run_asgi_app


def main(argv: Sequence[str] | None = None) -> int:
    """Run the Kairos CLI.

    Version: 0.1.0.
    """

    parser = build_parser()
    args = parser.parse_args(argv)
    command = args.command
    if command == "version":
        print(__version__)
        return 0
    if command == "doctor":
        print(doctor_report())
        return 0
    if command == "new":
        create_project(Path(args.path), args.name)
        print(f"Created Kairos project at {args.path}")
        return 0
    if command == "generate":
        created_path = generate_artifact(args.kind, args.name, Path(args.path))
        print(f"Created {created_path}")
        return 0
    if command == "run":
        try:
            return run_asgi_app(args.app, host=args.host, port=args.port)
        except RuntimeError as exc:
            print(str(exc), file=sys.stderr)
            return 1
    parser.print_help()
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build the Kairos CLI argument parser.

    Version: 0.1.0.
    """

    parser = argparse.ArgumentParser(prog="kai")
    subcommands = parser.add_subparsers(dest="command")
    subcommands.add_parser("version")
    subcommands.add_parser("doctor")
    new_parser = subcommands.add_parser("new")
    new_parser.add_argument("path")
    new_parser.add_argument("--name", default=None)
    generate_parser = subcommands.add_parser("generate")
    generate_parser.add_argument("kind", choices=SUPPORTED_ARTIFACTS)
    generate_parser.add_argument("name")
    generate_parser.add_argument("--path", default=".")
    run_parser = subcommands.add_parser("run")
    run_parser.add_argument("app")
    run_parser.add_argument("--host", default="127.0.0.1")
    run_parser.add_argument("--port", type=int, default=8000)
    return parser
