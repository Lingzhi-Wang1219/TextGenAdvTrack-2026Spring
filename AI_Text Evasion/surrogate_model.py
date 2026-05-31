from __future__ import annotations

import pandas as pd


def make_inputs(df: pd.DataFrame) -> pd.Series:
    return df["text"].fillna("").astype(str)


def predict_human_proba(vectorizer, model, df: pd.DataFrame):
    x = vectorizer.transform(make_inputs(df))
    return model.predict_proba(x)[:, 1]


def predict_labels(vectorizer, model, df: pd.DataFrame, human_threshold: float = 0.85):
    human_proba = predict_human_proba(vectorizer, model, df)
    return (human_proba >= human_threshold).astype(int)

