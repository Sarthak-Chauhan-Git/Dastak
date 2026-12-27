"""Train and freeze the selected model without reading holdout outcomes."""

import argparse
import sys
from pathlib import Path

import psycopg

from .data.cohorts import fetch_training_orders
from .models.frozen import save_frozen_model


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/models/dastak_logistic_v1"))
    args = parser.parse_args(argv)
    if args.output_dir.exists():
        print("Artifact directory already exists", file=sys.stderr)
        return 1
    try:
        manifest = save_frozen_model(fetch_training_orders(), args.output_dir)
    except (ValueError, OSError, psycopg.Error) as exc:
        print(f"Freeze failed: {type(exc).__name__}", file=sys.stderr)
        return 1
    print(f"Frozen {manifest['policy']['model_version']} using {manifest['training_orders']} orders")
    print(f"Artifact saved to {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
