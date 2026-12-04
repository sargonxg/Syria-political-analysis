#!/usr/bin/env python3
"""Lightweight smoke check: build the policy case and assert key artifacts exist."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    "index.html",
    "document.txt",
    "receipt.json",
    "model.json",
    "graph.jsonld",
    "evaluation.json",
    "research.sqlite3",
    "source.html",
    "contexts/action-plan.json",
    "contexts/action-plan.txt",
    "contexts/memoranda.json",
    "contexts/memoranda.txt",
    "contexts/review.json",
    "contexts/review.txt",
    "contexts/limits.json",
    "contexts/limits.txt",
)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        help="Directory for the built case (default: a fresh temporary directory)",
    )
    parser.add_argument(
        "--keep",
        action="store_true",
        help="Keep the output directory even when --output is omitted",
    )
    args = parser.parse_args(argv)

    temporary = None
    if args.output is None:
        # build_policy_case.py requires the output path to not exist yet
        # (mkdir exist_ok=False), so allocate a unique path without creating it.
        temporary = Path(tempfile.mkdtemp(prefix="policy-case-smoke-"))
        shutil.rmtree(temporary)
        output = temporary
    else:
        output = args.output.expanduser().resolve()
        if output.exists():
            parser.exit(2, f"Smoke refused: output already exists: {output}\n")

    command = [
        sys.executable,
        str(ROOT / "scripts" / "build_policy_case.py"),
        "--output",
        str(output),
    ]
    try:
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

        summary = json.loads(result.stdout)
        missing = [name for name in REQUIRED if not (output / name).is_file()]
        if missing:
            sys.stderr.write(
                "Smoke refused: missing required artifacts:\n"
                + "\n".join(f"  - {name}" for name in missing)
                + "\n"
            )
            return 2

        index = (output / "index.html").read_text(encoding="utf-8")
        for needle in (
            "TACITUS · Local policy-document case",
            'id="task"',
            "research.sqlite3",
            "Showing:",
        ):
            if needle not in index:
                sys.stderr.write(
                    f"Smoke refused: index.html is missing expected content: {needle!r}\n"
                )
                return 2

        report = {
            "ok": True,
            "output": str(output),
            "required_files": len(REQUIRED),
            "reopen_verified": bool(summary.get("reopen_verified")),
            "tasks": summary.get("tasks"),
            "network_calls": summary.get("network_calls"),
            "model_calls": summary.get("model_calls"),
        }
        print(json.dumps(report, indent=2))
        return 0
    finally:
        if temporary is not None and not args.keep:
            shutil.rmtree(temporary, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
