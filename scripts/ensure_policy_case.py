#!/usr/bin/env python3
"""Build output/policy-case only when absent; print the local open URL command."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "output" / "policy-case"
MARKER = "index.html"


def ready(directory: Path) -> bool:
    return (directory / MARKER).is_file()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Policy-case directory (default: output/policy-case)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8768,
        help="Port printed in the open-URL instructions",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Refuse if the directory already exists (build_policy_case never overwrites)",
    )
    args = parser.parse_args(argv)
    output = args.output.expanduser().resolve()

    if ready(output) and not args.force:
        print(f"Policy case already present: {output}", file=sys.stderr)
    else:
        if output.exists():
            parser.exit(
                2,
                f"Refused: {output} exists but is incomplete or --force was set; "
                "choose a new path (build never overwrites).\n",
            )
        output.parent.mkdir(parents=True, exist_ok=True)
        command = [
            sys.executable,
            str(ROOT / "scripts" / "build_policy_case.py"),
            "--output",
            str(output),
        ]
        result = subprocess.run(
            command,
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            sys.stderr.write(result.stderr or result.stdout or "build failed\n")
            return result.returncode or 2
        if not ready(output):
            sys.stderr.write(f"Build finished but {MARKER} is missing under {output}\n")
            return 2
        print(f"Built policy case: {output}", file=sys.stderr)

    url = f"http://127.0.0.1:{args.port}/"
    print("Open the inspectable case with:")
    print(
        f"python3 -m http.server {args.port} --bind 127.0.0.1 --directory {output}"
    )
    print(f"Then open {url}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
