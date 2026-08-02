"""
LinguaCore Translator — Italian → English pre-processor.

This module sits at the very start of the encoding pipeline.
When a human writes in Italian, the translator produces an English
intermediate form that the encoder can then compress into LC.

Strategy
--------
1. Word-by-word replacement using IT_TO_EN dictionary (lingua_core/dictionary.py)
2. Multi-word phrase detection (e.g. "per favore" → "please")
3. Question pattern detection regardless of language
4. Cleanup: remove empty tokens, normalize whitespace

The output is NOT perfect English — it's an intermediate form
optimized for the encoder's pattern-matching, not for human reading.
"""

from __future__ import annotations

import re
from typing import Tuple

from .dictionary import IT_TO_EN


# ─────────────────────────────────────────────
# Multi-word Italian phrases (checked first)
# ─────────────────────────────────────────────

_PHRASES: list[Tuple[str, str]] = [
    # Question openers
    ("puoi per favore",         "please"),
    ("potresti per favore",     "please"),
    ("per favore",              "please"),
    ("per piacere",             "please"),
    ("potresti dirmi",          "could you tell me"),
    ("potresti mostrarmi",      "could you show me"),
    ("potresti inviarmi",       "could you send me"),
    ("puoi dirmi",              "can you tell me"),
    ("puoi mostrarmi",          "can you show me"),
    ("puoi inviarmi",           "can you send me"),
    ("mi puoi dire",            "can you tell me"),
    ("cosa è",                  "what is"),
    ("cos'è",                   "what is"),
    ("che cosa",                "what"),
    ("in tempo reale",          "live"),
    ("in esecuzione",           "running"),
    ("in corso",                "running"),
    ("in attesa",               "pending"),
    ("tutti gli agenti",        "all agents"),
    ("tutti i",                 "all"),
    ("tutte le",                "all"),
    ("stato attuale",           "current status"),
    ("stato corrente",          "current status"),
    ("memoria condivisa",       "shared memory"),
    ("stream corrente",         "stream.curr"),
    ("stream attivo",           "stream.curr"),
    ("agente corrente",         "current agent"),
    ("token per token",         "token-by-token"),
    ("in modo asincrono",       "asynchronously"),
    ("con confidenza",          "with confidence"),
    ("ad alta velocità",        "fast"),
    ("immediatamente",          "immediately"),
    ("subito",                  "immediately"),
]


# ─────────────────────────────────────────────
# Main translator function
# ─────────────────────────────────────────────

def translate_it_to_en(text: str) -> str:
    """
    Translate an Italian string into an English intermediate form.

    Parameters
    ----------
    text : str
        Input text, potentially Italian or mixed IT/EN.

    Returns
    -------
    str
        Normalized English intermediate form.
    """
    text = text.strip()

    # 1. Lowercase for matching (we'll preserve case logic is minimal here)
    working = text.lower()

    # 2. Multi-word phrase substitution (order matters — longer first)
    for phrase, replacement in sorted(_PHRASES, key=lambda x: -len(x[0])):
        working = working.replace(phrase, replacement)

    # 3. Tokenize
    tokens = re.split(r"(\s+|[,;:!?\.\(\)\[\]\"'])", working)

    # 4. Word-by-word substitution
    result_tokens: list[str] = []
    for token in tokens:
        stripped = token.strip()
        if not stripped:
            continue
        # Preserve punctuation that matters (? becomes part of intent detection)
        if stripped in ("?", "!", ".", ",", ";", ":", "(", ")", "[", "]"):
            result_tokens.append(stripped)
            continue
        # Look up in IT→EN dictionary
        translated = IT_TO_EN.get(stripped, stripped)
        if translated:  # skip empty mappings (articles etc.)
            result_tokens.append(translated)

    # 5. Reassemble
    result = " ".join(result_tokens)

    # 6. Normalize whitespace
    result = re.sub(r"\s+", " ", result).strip()

    # 7. Fix spacing around punctuation
    result = re.sub(r"\s+([?!.,;:])", r"\1", result)

    return result


def is_italian(text: str) -> bool:
    """
    Heuristic check: does this text look like Italian?
    Checks for common Italian function words.
    """
    it_markers = {
        "il", "lo", "la", "le", "gli", "un", "una", "uno",
        "del", "della", "dello", "dei", "degli", "delle",
        "sono", "sei", "siamo", "questo", "questa", "questi",
        "che", "chi", "cosa", "perché", "quando", "dove", "come",
        "puoi", "potresti", "riesci", "avvia", "ferma", "invia",
    }
    words = set(text.lower().split())
    overlap = words & it_markers
    return len(overlap) >= 1


def preprocess(text: str) -> Tuple[str, bool]:
    """
    Smart pre-processor: auto-detects language and translates if Italian.

    Returns
    -------
    (processed_text, was_translated)
    """
    if is_italian(text):
        return translate_it_to_en(text), True
    return text, False
