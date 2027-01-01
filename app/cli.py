"""Run a full trial from the command line: python -m app.cli"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from app.models import OpenRouterClient
from app.protocol import write_run
from app.trial import ROOT, load_charge_sheet, load_panel, load_prompts, run_trial


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run the Tribunal on case TRB-JS-001")
    ap.add_argument("--out", type=Path, default=ROOT / "runs", help="folder for run outputs")
    args = ap.parse_args(argv)

    def show(kind: str, data: dict) -> None:
        if kind == "started":
            print(f"→ {data['role']} ({data['model']})", flush=True)
        elif kind == "finished":
            print(f"✓ {data['role']}  ${data['cost_usd']:.4f}", flush=True)
        elif kind == "failed":
            print(f"✗ {data['role']} {data['reason']}", flush=True)
        elif kind == "skipped":
            print(f"✗ {data['role']} skipped: cost limit", flush=True)

    result = run_trial(OpenRouterClient(), load_charge_sheet(), load_prompts(), load_panel(), show)
    folder = write_run(result, args.out)
    print(f"\nProtocol and budget written to {folder}")
    return 1 if result.aborted else 0


if __name__ == "__main__":
    sys.exit(main())
