"""
LinguaCore Grammar v1.0
=======================
Formal definition of the LinguaCore (LC) language structure.

Format:
    <INTENT>:<SUBJECT>→<VERB>[→<OBJECT>][{<PARAMS>}][@<CTX>]

Example:
    !Q:$self→anl→txt{mode=sent}@sess1.3
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, Optional


# ─────────────────────────────────────────────
# Intent codes
# ─────────────────────────────────────────────

class Intent(Enum):
    """
    The eight canonical intents of LinguaCore.

    Chosen to cover the full space of AI-agent communication primitives
    without overlap. Every message MUST carry exactly one intent.
    """
    QUERY    = "!Q"   # Request for information / question
    COMMAND  = "!C"   # Imperative action / directive
    INFORM   = "!I"   # Declarative statement / assertion
    RESPONSE = "!R"   # Direct reply to a prior !Q
    ERROR    = "!E"   # Error / failure report
    ACK      = "!K"   # Acknowledgement / confirmation
    WATCH    = "!W"   # Subscribe / monitor a resource
    CANCEL   = "!X"   # Cancel / interrupt / stop

    # Human-readable labels used in CLI / decoder
    @property
    def label(self) -> str:
        return {
            "!Q": "QUERY",
            "!C": "COMMAND",
            "!I": "INFORM",
            "!R": "RESPONSE",
            "!E": "ERROR",
            "!K": "ACK",
            "!W": "WATCH",
            "!X": "CANCEL",
        }[self.value]

    @classmethod
    def from_code(cls, code: str) -> "Intent":
        for member in cls:
            if member.value == code:
                return member
        raise ValueError(f"Unknown intent code: {code!r}")


# ─────────────────────────────────────────────
# Reserved subject references
# ─────────────────────────────────────────────

BUILTIN_SUBJECTS: Dict[str, str] = {
    "$self": "the sender agent",
    "$all":  "all connected agents",
    "$sys":  "the kernel / system",
    "$usr":  "the human user",
}

AGENT_REF_PATTERN = re.compile(r"^\$[a-zA-Z0-9_\-]+$")


def is_valid_subject(s: str) -> bool:
    """Accepts $self, $all, $sys, $usr, or any $<agent_id>."""
    return bool(AGENT_REF_PATTERN.match(s))


# ─────────────────────────────────────────────
# Token rules
# ─────────────────────────────────────────────

LC_TOKEN_PATTERN   = re.compile(r"^[a-z][a-z0-9_\.]{0,15}$")
PARAM_KEY_PATTERN  = re.compile(r"^[a-z][a-z0-9_]{0,15}$")

def is_valid_token(t: str) -> bool:
    return bool(LC_TOKEN_PATTERN.match(t))


# ─────────────────────────────────────────────
# LCMessage — the canonical in-memory form
# ─────────────────────────────────────────────

@dataclass
class LCMessage:
    """
    A fully-parsed LinguaCore message.

    Attributes
    ----------
    intent      : Intent code (!Q, !C, …)
    subject     : Sender/actor reference ($self, $all, $agent_id)
    verb        : Action token from the LC dictionary (e.g. 'anl', 'gen')
    object_     : Optional target token or quoted literal
    params      : Optional key=value pairs enclosed in {}
    context_ref : Optional session context pointer (@session.turn)
    raw         : The original LC string (populated after parsing)
    """
    intent:      Intent
    subject:     str
    verb:        str
    object_:     Optional[str]            = None
    params:      Dict[str, str]           = field(default_factory=dict)
    context_ref: Optional[str]            = None
    raw:         Optional[str]            = field(default=None, repr=False)

    # ── Serialization ──────────────────────────────────────────────────

    # ── Compound frame helpers ──────────────────────────────────────────

    @property
    def verbs(self) -> list[str]:
        """Return the list of verbs (split on '+' for compound frames)."""
        return self.verb.split("+") if "+" in self.verb else [self.verb]

    @property
    def is_compound(self) -> bool:
        """True if this message contains multiple actions."""
        return "+" in self.verb

    # ── Serialization ──────────────────────────────────────────────────

    def to_lc(self) -> str:
        """Serialize to canonical LinguaCore string."""
        frame = f"{self.subject}→{self.verb}"
        if self.object_:
            frame += f"→{self.object_}"
        result = f"{self.intent.value}:{frame}"
        if self.params:
            kv = ",".join(f"{k}={v}" for k, v in self.params.items())
            result += f"{{{kv}}}"
        if self.context_ref:
            result += f"@{self.context_ref}"
        return result

    # Keep backward-compatible alias
    def to_string(self) -> str:
        return self.to_lc()

    # ── Parsing ────────────────────────────────────────────────────────

    @classmethod
    def from_lc(cls, s: str) -> "LCMessage":
        """Parse a LinguaCore string into an LCMessage."""
        s = s.strip()
        original = s

        # Extract optional context ref  @…
        ctx_ref: Optional[str] = None
        if "@" in s:
            # Last '@' is the context separator
            idx = s.rfind("@")
            ctx_ref = s[idx + 1:]
            s = s[:idx]

        # Extract optional params  {…}
        params: Dict[str, str] = {}
        param_match = re.search(r"\{([^}]*)\}$", s)
        if param_match:
            raw_params = param_match.group(1)
            s = s[: param_match.start()]
            for kv in raw_params.split(","):
                kv = kv.strip()
                if "=" in kv:
                    k, v = kv.split("=", 1)
                    params[k.strip()] = v.strip()

        # Split intent : frame
        if ":" not in s:
            raise ValueError(f"Missing intent separator ':' in: {original!r}")
        intent_code, frame = s.split(":", 1)

        try:
            intent = Intent.from_code(intent_code)
        except ValueError:
            raise ValueError(f"Unknown intent {intent_code!r} in: {original!r}")

        # Split frame by →
        parts = [p.strip() for p in frame.split("→")]
        if len(parts) < 2:
            raise ValueError(f"Frame must have at least SUBJECT→VERB: {original!r}")

        subject = parts[0]
        verb    = parts[1]
        obj     = parts[2] if len(parts) > 2 else None

        return cls(
            intent=intent,
            subject=subject,
            verb=verb,
            object_=obj,
            params=params,
            context_ref=ctx_ref,
            raw=original,
        )

    # ── Helpers ─────────────────────────────────────────────────────────

    def validate(self) -> list[str]:
        """Return a list of validation errors (empty = valid)."""
        errors: list[str] = []
        if not is_valid_subject(self.subject):
            errors.append(f"Invalid subject: {self.subject!r}")
        if not is_valid_token(self.verb):
            errors.append(f"Invalid verb token: {self.verb!r}")
        if self.object_ and not (
            is_valid_token(self.object_) or self.object_.startswith('"')
        ):
            errors.append(f"Invalid object token: {self.object_!r}")
        return errors

    def is_valid(self) -> bool:
        return len(self.validate()) == 0

    def __str__(self) -> str:
        return self.to_lc()


# ─────────────────────────────────────────────
# Convenience helpers
# ─────────────────────────────────────────────

def parse(lc_string: str) -> LCMessage:
    """Top-level parse helper. Alias for LCMessage.from_lc()."""
    return LCMessage.from_lc(lc_string)


def build(
    intent: Intent,
    subject: str,
    verb: str,
    object_: Optional[str] = None,
    **params: str,
) -> LCMessage:
    """Convenience constructor for LCMessage."""
    return LCMessage(
        intent=intent,
        subject=subject,
        verb=verb,
        object_=object_,
        params=dict(params),
    )
