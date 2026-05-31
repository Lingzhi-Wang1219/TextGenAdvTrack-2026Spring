from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
from joblib import dump

from model import fit_detector


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Training CSV path with text,label columns.")
    parser.add_argument("--output", required=True, help="Output path for the trained joblib model.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    df = pd.read_csv(args.input)
    vectorizer, model = fit_detector(df)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    dump({"vectorizer": vectorizer, "model": model}, output)
    print(f"Wrote trained detector: {output}")


if __name__ == "__main__":
    main()
