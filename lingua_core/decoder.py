"""
LinguaCore Decoder
==================
Converts a LinguaCore (LC) string back into natural English.

The decoder is deterministic and template-based — no LLM required.
It produces grammatically correct English from LC structures.

Pipeline
--------
    LC string
        │
        ▼ [1] Parse → LCMessage
        │
        ▼ [2] Resolve tokens → English words
        │
        ▼ [3] Assemble sentence from template
        │
    English output
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .grammar import Intent, LCMessage
from .dictionary import lc_to_en
from .grammar import BUILTIN_SUBJECTS


# ══════════════════════════════════════════════════════════════════
# SUBJECT RESOLUTION
# ══════════════════════════════════════════════════════════════════

def _resolve_subject(subj: str) -> str:
    """Convert a subject token to natural English."""
    if subj in BUILTIN_SUBJECTS:
        return {
            "$self": "I",
            "$all":  "all agents",
            "$sys":  "the system",
            "$usr":  "the user",
        }[subj]
    if subj.startswith("$"):
        return f"agent '{subj[1:]}'"
    return subj


def _resolve_verb(verb: str) -> str:
    """Resolve a verb token (simple or compound) to natural English."""
    if "+" in verb:
        parts = [lc_to_en(v) for v in verb.split("+")]
        return " and ".join(parts)
    return lc_to_en(verb)


# ══════════════════════════════════════════════════════════════════
# SENTENCE TEMPLATES per INTENT
# ══════════════════════════════════════════════════════════════════

def _format_params(params: dict) -> str:
    """Format params dict into a readable English phrase."""
    if not params:
        return ""
    parts = []
    _PARAM_LABELS = {
        "conf":    "confidence",
        "score":   "score",
        "lim":     "limit",
        "mode":    "mode",
        "k":       "key",
        "v":       "value",
        "tgt":     "target",
        "ver":     "version",
        "tmo":     "timeout",
        "fmt":     "format",
        "stream":  "streaming",
        "async":   "async",
        "retry":   "retry",
    }
    for k, v in params.items():
        label = _PARAM_LABELS.get(k, k)
        # Resolve value through dictionary
        v_en = lc_to_en(v) if not v.replace(".", "").isdigit() else v
        parts.append(f"{label}={v_en}")
    return " [" + ", ".join(parts) + "]"


def _build_sentence(msg: LCMessage) -> str:
    """Build a natural English sentence from a parsed LCMessage."""
    subj_en  = _resolve_subject(msg.subject)
    verb_en  = _resolve_verb(msg.verb)
    obj_en   = lc_to_en(msg.object_) if msg.object_ else None
    param_en = _format_params(msg.params)

    intent = msg.intent

    # ── !Q — QUERY ──────────────────────────────────────────────
    if intent == Intent.QUERY:
        if obj_en:
            return f"What is the {obj_en} of {verb_en}?{param_en}"
        else:
            return f"Please {verb_en} and provide the result.{param_en}"

    # ── !C — COMMAND ─────────────────────────────────────────────
    if intent == Intent.COMMAND:
        subj_str = "" if subj_en == "I" else f"{subj_en}: "
        if obj_en:
            return f"{subj_str}Please {verb_en} the {obj_en}.{param_en}"
        else:
            return f"{subj_str}Please {verb_en}.{param_en}"

    # ── !I — INFORM ──────────────────────────────────────────────
    if intent == Intent.INFORM:
        if obj_en:
            return f"{subj_en} {verb_en}(s) the {obj_en}.{param_en}"
        else:
            return f"{subj_en} {verb_en}(s).{param_en}"

    # ── !R — RESPONSE ────────────────────────────────────────────
    if intent == Intent.RESPONSE:
        if obj_en:
            return f"Result: {verb_en} → {obj_en}.{param_en}"
        else:
            return f"Result: {verb_en}.{param_en}"

    # ── !E — ERROR ───────────────────────────────────────────────
    if intent == Intent.ERROR:
        if obj_en:
            return f"Error: failed to {verb_en} {obj_en}.{param_en}"
        else:
            return f"Error: {verb_en} failed.{param_en}"

    # ── !K — ACK ─────────────────────────────────────────────────
    if intent == Intent.ACK:
        if obj_en:
            return f"Acknowledged: {verb_en} of {obj_en} confirmed.{param_en}"
        else:
            return f"Acknowledged: {verb_en} confirmed.{param_en}"

    # ── !W — WATCH ───────────────────────────────────────────────
    if intent == Intent.WATCH:
        if obj_en:
            return f"{subj_en} is now monitoring {obj_en} via {verb_en}.{param_en}"
        else:
            return f"{subj_en} is now monitoring {verb_en}.{param_en}"

    # ── !X — CANCEL ──────────────────────────────────────────────
    if intent == Intent.CANCEL:
        if obj_en:
            return f"Cancel: stop {verb_en} of {obj_en} immediately.{param_en}"
        else:
            return f"Cancel: stop {verb_en} immediately.{param_en}"

    # Fallback
    return f"[{intent.value}] {subj_en} → {verb_en}" + (f" → {obj_en}" if obj_en else "") + param_en


# ══════════════════════════════════════════════════════════════════
# DECODE RESULT
# ══════════════════════════════════════════════════════════════════

@dataclass
class DecodeResult:
    english: str
    message: LCMessage
    lc: str

    def __str__(self) -> str:
        return self.english


# ══════════════════════════════════════════════════════════════════
# MAIN DECODER
# ══════════════════════════════════════════════════════════════════

class Decoder:
    """
    LinguaCore Decoder.

    Usage
    -----
        dec = Decoder()
        result = dec.decode("!C:$self→anl→txt{mode=sent}")
        print(result.english)
        # → Please analyze the text. [mode=sentiment]
    """

    def decode(self, lc_string: str) -> DecodeResult:
        """
        Decode a LinguaCore string to natural English.

        Parameters
        ----------
        lc_string : str
            A valid LinguaCore message string.

        Returns
        -------
        DecodeResult with the English output and parsed message.
        """
        lc_string = lc_string.strip()

        try:
            msg = LCMessage.from_lc(lc_string)
        except ValueError as e:
            return DecodeResult(
                english=f"[Parse error: {e}]",
                message=None,  # type: ignore
                lc=lc_string,
            )

        english = _build_sentence(msg)

        # Append context reference note if present
        if msg.context_ref:
            english += f" (ref: {msg.context_ref})"

        return DecodeResult(english=english, message=msg, lc=lc_string)

    def decode_many(self, lc_strings: list[str]) -> list[DecodeResult]:
        """Decode a batch of LC strings."""
        return [self.decode(s) for s in lc_strings]


# ── Module-level convenience ─────────────────────────────────────

_default_decoder = Decoder()


def decode(lc_string: str) -> DecodeResult:
    """Module-level decode helper. Uses a shared default Decoder instance."""
    return _default_decoder.decode(lc_string)
