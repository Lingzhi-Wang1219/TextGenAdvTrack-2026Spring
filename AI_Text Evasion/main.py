from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd
from joblib import load

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "AI_Text Evasion" / "models" / "surrogate_detector.joblib"
sys.path.insert(0, str(PROJECT_ROOT / "AI_Text Evasion"))

from attack import attack_text
from surrogate_model import predict_labels


HUMAN_THRESHOLD = 0.85


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Input CSV path with prompt,text columns.")
    parser.add_argument("--output", required=True, help="Output CSV path for the evasion submission.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    df = pd.read_csv(args.input)

    if "label" in df.columns:
        attack_mask = df["label"].astype(int).eq(0)
    else:
        bundle = load(MODEL_PATH)
        predicted_label = predict_labels(
            bundle["vectorizer"],
            bundle["model"],
            df,
            human_threshold=HUMAN_THRESHOLD,
        )
        attack_mask = pd.Series(predicted_label == 0, index=df.index)

    out = df[["prompt", "text"]].copy()
    out.loc[attack_mask.to_numpy(), "text"] = out.loc[attack_mask.to_numpy(), "text"].map(attack_text)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(output, index=False, encoding="utf-8")
    print(f"Wrote {output} with {int(attack_mask.sum())} attacked rows.")


if __name__ == "__main__":
    main()

