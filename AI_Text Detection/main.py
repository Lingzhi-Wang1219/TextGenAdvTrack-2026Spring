from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import pandas as pd
from joblib import load

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "AI_Text Detection" / "models" / "surrogate_detector.joblib"
sys.path.insert(0, str(PROJECT_ROOT / "AI_Text Detection"))

from model import predict_human_proba


HUMAN_THRESHOLD = 0.85


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Input CSV path with prompt,text columns.")
    parser.add_argument("--output", required=True, help="Output XLSX path for the detection submission.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    started = time.perf_counter()

    df = pd.read_csv(args.input)
    bundle = load(MODEL_PATH)
    human_proba = predict_human_proba(bundle["vectorizer"], bundle["model"], df)
    predicted_label = (human_proba >= HUMAN_THRESHOLD).astype(int)
    elapsed = time.perf_counter() - started

    predictions = pd.DataFrame(
        {
            "prompt": df["prompt"],
            "text_prediction": predicted_label,
        }
    )
    timing = pd.DataFrame(
        {
            "Data Volume": [len(predictions)],
            "Time": [elapsed],
        }
    )

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        predictions.to_excel(writer, sheet_name="predictions", index=False)
        timing.to_excel(writer, sheet_name="time", index=False)

    print(f"Wrote detection submission: {output}")


if __name__ == "__main__":
    main()
