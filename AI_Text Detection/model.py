from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import FeatureUnion


@dataclass
class EvalMetrics:
    auc: float
    accuracy: float
    f1: float


def build_vectorizer() -> FeatureUnion:
    return FeatureUnion(
        [
            (
                "word",
                TfidfVectorizer(
                    analyzer="word",
                    ngram_range=(1, 2),
                    min_df=2,
                    max_df=0.95,
                    sublinear_tf=True,
                    strip_accents=None,
                    max_features=180_000,
                ),
            ),
            (
                "char",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    min_df=2,
                    max_df=0.98,
                    sublinear_tf=True,
                    max_features=220_000,
                ),
            ),
        ],
        n_jobs=1,
    )


def make_inputs(df: pd.DataFrame) -> pd.Series:
    return df["text"].fillna("").astype(str)


def fit_detector(df: pd.DataFrame) -> tuple[FeatureUnion, LogisticRegression]:
    vectorizer = build_vectorizer()
    x = vectorizer.fit_transform(make_inputs(df))
    y = df["label"].astype(int).to_numpy()
    model = LogisticRegression(
        C=3.0,
        max_iter=1000,
        solver="saga",
        class_weight="balanced",
        n_jobs=1,
        random_state=2026,
    )
    model.fit(x, y)
    return vectorizer, model


def predict_human_proba(vectorizer: FeatureUnion, model: LogisticRegression, df: pd.DataFrame) -> np.ndarray:
    x = vectorizer.transform(make_inputs(df))
    return model.predict_proba(x)[:, 1]


def evaluate_scores(y_true: np.ndarray, human_proba: np.ndarray) -> EvalMetrics:
    pred = (human_proba >= 0.5).astype(int)
    return EvalMetrics(
        auc=float(roc_auc_score(y_true, human_proba)),
        accuracy=float(accuracy_score(y_true, pred)),
        f1=float(f1_score(y_true, pred)),
    )


def split_validation(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    train_df, holdout_df = train_test_split(
        df,
        test_size=0.25,
        random_state=2026,
        stratify=df["label"].astype(int),
    )
    return train_df.reset_index(drop=True), holdout_df.reset_index(drop=True)


def append_dense_features(texts: list[str]) -> sparse.csr_matrix:
    lengths = np.array([len(t) for t in texts], dtype=float)
    words = np.array([max(1, len(str(t).split())) for t in texts], dtype=float)
    punct = np.array([sum(1 for c in str(t) if c in ".,;:!?") for t in texts], dtype=float)
    digits = np.array([sum(1 for c in str(t) if c.isdigit()) for t in texts], dtype=float)
    caps = np.array([sum(1 for c in str(t) if "A" <= c <= "Z") for t in texts], dtype=float)
    dense = np.vstack(
        [
            np.log1p(lengths),
            np.log1p(words),
            punct / np.maximum(words, 1),
            digits / np.maximum(lengths, 1),
            caps / np.maximum(lengths, 1),
        ]
    ).T
    return sparse.csr_matrix(dense)
