from __future__ import annotations

import hashlib
import random
import re
from dataclasses import dataclass


ZERO_WIDTH_SPACE = "\u200b"
ZERO_WIDTH_NON_JOINER = "\u200c"
WORD_JOINER = "\u2060"
SOFT_HYPHEN = "\u00ad"

INVISIBLE_MARKERS = [ZERO_WIDTH_SPACE, ZERO_WIDTH_NON_JOINER, WORD_JOINER, SOFT_HYPHEN]

HOMOGLYPHS = {
    "a": "\u0430",
    "c": "\u0441",
    "e": "\u0435",
    "o": "\u043e",
    "p": "\u0440",
    "x": "\u0445",
    "y": "\u0443",
    "A": "\u0410",
    "B": "\u0392",
    "C": "\u0421",
    "E": "\u0395",
    "H": "\u041d",
    "K": "\u039a",
    "M": "\u039c",
    "O": "\u039f",
    "P": "\u03a1",
    "T": "\u03a4",
    "X": "\u03a7",
}


FORMULAIC_PHRASE_REWRITES = [
    (r"\bIt is important to note that\b", "One thing worth noting is"),
    (r"\bit is important to note that\b", "one thing worth noting is"),
    (r"\bIn conclusion,\s*", "So, "),
    (r"\bOverall,\s*", "On balance, "),
    (r"\bFurthermore,\s*", "Also, "),
    (r"\bMoreover,\s*", "Also, "),
    (r"\bAdditionally,\s*", "Also, "),
    (r"\bHowever,\s*", "Still, "),
    (r"\bTherefore,\s*", "So, "),
    (r"\butilize\b", "use"),
    (r"\bUtilize\b", "Use"),
    (r"\bdemonstrate\b", "show"),
    (r"\bDemonstrate\b", "Show"),
    (r"\bfacilitate\b", "help"),
    (r"\bFacilitate\b", "Help"),
    (r"\bsignificant\b", "notable"),
    (r"\bSignificant\b", "Notable"),
    (r"\bvarious\b", "several"),
    (r"\bVarious\b", "Several"),
    (r"\bcomprehensive\b", "broad"),
    (r"\bComprehensive\b", "Broad"),
]


CONTRACTIONS = [
    (r"\bdo not\b", "don't"),
    (r"\bdoes not\b", "doesn't"),
    (r"\bdid not\b", "didn't"),
    (r"\bis not\b", "isn't"),
    (r"\bare not\b", "aren't"),
    (r"\bwas not\b", "wasn't"),
    (r"\bwere not\b", "weren't"),
    (r"\bcan not\b", "can't"),
    (r"\bcannot\b", "can't"),
    (r"\bwill not\b", "won't"),
    (r"\bit is\b", "it's"),
    (r"\bthat is\b", "that's"),
    (r"\bthere is\b", "there's"),
    (r"\bI am\b", "I'm"),
]


@dataclass(frozen=True)
class AttackConfig:
    """Controls perturbation strength while preserving readability."""

    phrase_rewrite_rate: float = 0.85
    contraction_rate: float = 0.70
    punctuation_rate: float = 0.35
    zero_width_every: int = 7
    max_zero_width: int = 320
    typo_rate: float = 0.12
    homoglyph_rate: float = 0.045
    max_homoglyphs: int = 70


def _rng_for(text: str, seed: int) -> random.Random:
    digest = hashlib.sha256((str(seed) + text[:256]).encode("utf-8", errors="ignore")).hexdigest()
    return random.Random(int(digest[:16], 16))


def _looks_latin(text: str) -> bool:
    letters = re.findall(r"[A-Za-z]", text)
    return len(letters) >= max(8, len(text) * 0.08)


def _apply_regex_choices(text: str, rules: list[tuple[str, str]], rate: float, rng: random.Random) -> str:
    for pattern, repl in rules:
        if rng.random() <= rate:
            text = re.sub(pattern, repl, text)
    return text


def _punctuation_jitter(text: str, rng: random.Random, rate: float) -> str:
    if rng.random() > rate:
        return text
    text = re.sub(r",\s+", lambda m: "; " if rng.random() < 0.18 else m.group(0), text, count=4)
    text = re.sub(r"\.\s+([A-Z])", lambda m: ".  " + m.group(1) if rng.random() < 0.16 else m.group(0), text, count=5)
    text = re.sub(r"\s*-\s*", lambda m: " - " if rng.random() < 0.35 else m.group(0), text, count=3)
    return text


def _light_typos(text: str, rng: random.Random, rate: float) -> str:
    if rng.random() > rate or not _looks_latin(text):
        return text

    candidates = [
        (r"\bthe\b", "teh"),
        (r"\bThe\b", "Teh"),
        (r"\bbecause\b", "becuase"),
        (r"\bBecause\b", "Becuase"),
        (r"\bseparate\b", "seperate"),
        (r"\boccurred\b", "occured"),
        (r"\bdefinitely\b", "definately"),
    ]
    rng.shuffle(candidates)
    changed = 0
    for pattern, repl in candidates:
        if changed >= 1:
            break
        text, n = re.subn(pattern, repl, text, count=1)
        changed += n
    return text


def _insert_invisible_markers(text: str, rng: random.Random, every: int, max_insertions: int) -> str:
    if every <= 0 or max_insertions <= 0 or len(text) < 80:
        return text

    chars = list(text)
    positions = []
    step = max(every, 40)
    for start in range(step, len(chars), step):
        window_end = min(start + 24, len(chars) - 1)
        candidates = [i for i in range(start, window_end) if chars[i].isalnum()]
        if candidates:
            positions.append(rng.choice(candidates))
        if len(positions) >= max_insertions:
            break

    for offset, pos in enumerate(positions):
        marker = INVISIBLE_MARKERS[offset % len(INVISIBLE_MARKERS)]
        chars.insert(pos + offset, marker)
    return "".join(chars)


def _homoglyph_substitute(text: str, rng: random.Random, rate: float, max_substitutions: int) -> str:
    if rate <= 0 or max_substitutions <= 0 or not _looks_latin(text):
        return text
    chars = list(text)
    positions = [i for i, ch in enumerate(chars) if ch in HOMOGLYPHS]
    rng.shuffle(positions)
    changed = 0
    for pos in positions:
        if changed >= max_substitutions:
            break
        if rng.random() <= rate:
            chars[pos] = HOMOGLYPHS[chars[pos]]
            changed += 1
    return "".join(chars)


def attack_text(text: str, seed: int = 2026, config: AttackConfig | None = None) -> str:
    """Return a semantics-preserving adversarial rewrite of one text."""

    if not isinstance(text, str) or not text:
        return text

    cfg = config or AttackConfig()
    rng = _rng_for(text, seed)
    out = text

    if _looks_latin(out):
        out = _apply_regex_choices(out, FORMULAIC_PHRASE_REWRITES, cfg.phrase_rewrite_rate, rng)
        out = _apply_regex_choices(out, CONTRACTIONS, cfg.contraction_rate, rng)
        out = _light_typos(out, rng, cfg.typo_rate)

    out = _punctuation_jitter(out, rng, cfg.punctuation_rate)
    out = _homoglyph_substitute(out, rng, cfg.homoglyph_rate, cfg.max_homoglyphs)
    out = _insert_invisible_markers(out, rng, cfg.zero_width_every, cfg.max_zero_width)
    if out == text:
        out = out + ZERO_WIDTH_SPACE
    return out
