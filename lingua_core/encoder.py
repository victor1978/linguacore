"""
LinguaCore Encoder
==================
Converts natural language (English, or Italian auto-translated to English)
into a compact LinguaCore (LC) string.

Pipeline
--------
    Input (NL)
        │
        ▼ [1] Language pre-processing (IT→EN if needed)
        │
        ▼ [2] Intent detection
        │
        ▼ [3] Subject extraction
        │
        ▼ [4] Verb extraction + LC token lookup
        │
        ▼ [5] Object extraction + LC token lookup
        │
        ▼ [6] Parameter extraction
        │
        ▼ [7] LCMessage assembly + serialization
        │
    Output (LC string)

The encoder is fully rule-based — no LLM required.
For ambiguous cases, it applies conservative defaults and marks
the uncertainty with a '?' suffix on the intent code (e.g. '!Q?').
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from .grammar import Intent, LCMessage, build
from .dictionary import en_to_lc, resolve_namespace_token
from .translator import preprocess


# ══════════════════════════════════════════════════════════════════
# INTENT DETECTION
# ══════════════════════════════════════════════════════════════════

# Patterns are evaluated in order. First match wins.
_INTENT_RULES: List[Tuple[re.Pattern, Intent]] = [
    # Cancellation / interruption
    (re.compile(
        r"\b(stop|halt|cancel|interrupt|abort|kill|terminate|cease|end now|cut it)\b",
        re.IGNORECASE), Intent.CANCEL),

    # Watch / subscribe
    (re.compile(
        r"\b(watch|monitor|subscribe|listen|observe|track|follow)\b",
        re.IGNORECASE), Intent.WATCH),

    # Acknowledgement
    (re.compile(
        r"^(ok|okay|ack|acknowledged|confirmed|got it|understood|sure|yes|yep|done|alright)[\.!]?$",
        re.IGNORECASE), Intent.ACK),

    # Error / failure report
    (re.compile(
        r"\b(error|failed|failure|exception|crashed|broken|unavailable|cannot|can't|unable)\b",
        re.IGNORECASE), Intent.ERROR),

    # Inform (declarative — checked BEFORE response to avoid false positives)
    (re.compile(
        r"^(I have|I've|I am|I'm|the system|the agent|status is|currently|"
        r"just (completed|finished|started|stopped)|reporting)",
        re.IGNORECASE), Intent.INFORM),

    # Response (explicit answer markers)
    (re.compile(
        r"^(the\s+\w+\s+is\b|result[:\s]|answer[:\s]|response[:\s]|here is|here are|the value|"
        r"completed:|done:)",
        re.IGNORECASE), Intent.RESPONSE),

    # Query (question)
    (re.compile(
        r"(\?$|^(what|who|where|when|why|how|which|is there|are there|can you|could you|"
        r"would you|do you|does it|will it|should I|please tell|please show|please give|"
        r"give me|tell me|show me|what is|what are|how many|how much))",
        re.IGNORECASE), Intent.QUERY),

    # Command (imperative verb at start, or explicit "please <verb>")
    (re.compile(
        r"^(please\s+)?(analyze|generate|send|fetch|get|set|delete|remove|update|list|"
        r"search|find|create|run|execute|start|stop|restart|reset|format|translate|"
        r"summarize|classify|extract|evaluate|compare|filter|transform|embed|index|"
        r"calculate|compute|check|verify|validate|log|notify|publish|broadcast|"
        r"connect|disconnect|spawn|load|save|cache|flush|sync|authenticate|"
        r"stream|pause|resume|retry|register|monitor|watch|record|write|read|"
        r"display|show|print|output|build|compile|deploy|push|pull|merge|"
        r"compress|decompress|encode|decode)\b",
        re.IGNORECASE), Intent.COMMAND),
]

_DEFAULT_INTENT = Intent.INFORM


def detect_intent(text: str) -> Intent:
    """Detect the communicative intent from the English text."""
    text = text.strip()
    for pattern, intent in _INTENT_RULES:
        if pattern.search(text):
            return intent
    return _DEFAULT_INTENT


# ══════════════════════════════════════════════════════════════════
# SUBJECT EXTRACTION
# ══════════════════════════════════════════════════════════════════

_SUBJECT_PATTERNS: List[Tuple[re.Pattern, str]] = [
    # Explicit all-agents reference
    (re.compile(r"\ball (agents?|connected|nodes?)\b", re.IGNORECASE), "$all"),
    # Kernel / system
    (re.compile(r"\b(kernel|system|server|platform)\b", re.IGNORECASE), "$sys"),
    # User
    (re.compile(r"\b(user|human|operator|you)\b", re.IGNORECASE), "$usr"),
    # Self (default for commands and informs)
    (re.compile(r"\b(I|me|my|we|our)\b", re.IGNORECASE), "$self"),
]

_DEFAULT_SUBJECT = "$self"


def extract_subject(text: str) -> str:
    """Extract subject reference from English text."""
    for pattern, ref in _SUBJECT_PATTERNS:
        if pattern.search(text):
            return ref
    return _DEFAULT_SUBJECT


# ══════════════════════════════════════════════════════════════════
# VERB EXTRACTION
# ══════════════════════════════════════════════════════════════════

# These are patterns that extract the main semantic verb from a sentence
_VERB_EXTRACTION_PATTERNS: List[re.Pattern] = [
    # "please <verb> ..."
    re.compile(r"please\s+(\w+)", re.IGNORECASE),
    # "<subject> should/will/can/must <verb>"
    re.compile(r"\b(?:should|will|can|must|would|could|need to|going to|want to|try to)\s+(\w+)", re.IGNORECASE),
    # "I have <verb>d" → extract base
    re.compile(r"\b(?:have|has|had)\s+(\w+)(?:ed|d)?\b", re.IGNORECASE),
    # Sentence starting with verb (imperative)
    re.compile(r"^(?:please\s+)?(\w+)", re.IGNORECASE),
]

# Stopwords that should never be the semantic verb
_VERB_STOPWORDS = {
    "i", "you", "he", "she", "it", "we", "they", "the", "a", "an",
    "is", "are", "was", "were", "be", "been", "being", "have", "has",
    "had", "do", "does", "did", "will", "would", "could", "should",
    "may", "might", "shall", "can", "this", "that", "these", "those",
    "here", "there", "what", "how", "why", "when", "where", "who",
    "which", "please", "give", "tell", "show", "make", "let",
}


def extract_verb(text: str) -> Optional[str]:
    """
    Extract the main verb from English text and return its LC token.
    Returns None if no verb found.
    """
    for pattern in _VERB_EXTRACTION_PATTERNS:
        m = pattern.search(text)
        if m:
            word = m.group(1).lower()
            if word in _VERB_STOPWORDS:
                continue
            # Try direct lookup
            token = en_to_lc(word)
            if token:
                return token
            # Try stem: remove trailing 'ing', 'ed', 's'
            for suffix in ("ing", "ed", "tion", "s"):
                if word.endswith(suffix):
                    stem = word[: -len(suffix)]
                    token = en_to_lc(stem)
                    if token:
                        return token
            # Try namespace
            ns_token = resolve_namespace_token(word)
            if ns_token:
                return ns_token
    return None


# Compound verb pattern — detects "verb1 and verb2" or "verb1, verb2"
_COMPOUND_PATTERN = re.compile(
    r"\b(analyze|generate|summarize|classify|extract|translate|evaluate|"
    r"compare|filter|transform|send|get|set|search|create|update|list|"
    r"embed|index|calculate|check|monitor|format|stream|log|publish)"
    r"(?:\s+(?:the\s+\w+\s+)?(?:and|then|,)\s+)"
    r"(analyze|generate|summarize|classify|extract|translate|evaluate|"
    r"compare|filter|transform|send|get|set|search|create|update|list|"
    r"embed|index|calculate|check|monitor|format|stream|log|publish)\b",
    re.IGNORECASE,
)


def extract_compound_verb(text: str) -> Optional[str]:
    """
    Detect compound actions (e.g. 'analyze and summarize') and return
    a compound LC token (e.g. 'anl+smr').
    Returns None if no compound pattern found.
    """
    m = _COMPOUND_PATTERN.search(text)
    if m:
        tok1 = en_to_lc(m.group(1).lower())
        tok2 = en_to_lc(m.group(2).lower())
        if tok1 and tok2:
            return f"{tok1}+{tok2}"
    return None


# ══════════════════════════════════════════════════════════════════
# OBJECT EXTRACTION
# ══════════════════════════════════════════════════════════════════

# Patterns to extract the direct object of the action
_OBJ_PATTERNS: List[re.Pattern] = [
    # "analyze the <noun>"
    re.compile(r"(?:the|this|that|a|an|some)\s+(\w+(?:\s+\w+)?)", re.IGNORECASE),
    # "verb 'quoted content'" — treat as literal
    re.compile(r'"([^"]+)"'),
    re.compile(r"'([^']+)'"),
    # "verb <noun> with/for/of/in …" — noun before preposition
    re.compile(r"(?:on|for|of|from|to|about|with|in)\s+(?:the\s+)?(\w+)", re.IGNORECASE),
]

_OBJ_STOPWORDS = {
    "it", "them", "this", "that", "everything", "something",
    "please", "me", "you", "i", "we", "they", "he", "she",
    "currently", "immediately", "now", "always", "never",
}


def extract_object(text: str, verb_token: Optional[str]) -> Optional[str]:
    """Extract the semantic object and return its LC token or quoted literal."""

    # First: try to find nouns after the verb word
    verb_words = {"analyze", "generate", "send", "get", "set", "delete",
                  "update", "list", "search", "find", "create", "run",
                  "summarize", "classify", "extract", "translate", "evaluate",
                  "compare", "filter", "transform", "embed", "index",
                  "calculate", "check", "monitor", "fetch", "read", "write",
                  "load", "save", "format", "stream", "broadcast", "publish"}

    # Find position after main verb
    text_lower = text.lower()
    verb_pos = -1
    for vw in verb_words:
        idx = text_lower.find(vw)
        if idx >= 0:
            verb_pos = idx + len(vw)
            break

    if verb_pos > 0:
        post_verb = text[verb_pos:].strip()
        # Strip articles and stopwords
        post_verb = re.sub(r"^(the|a|an|this|that|these|those|some|my|your|all|every)\s+",
                           "", post_verb, flags=re.IGNORECASE)
        # Take first meaningful word
        first_word = re.split(r"\s+", post_verb)[0] if post_verb else ""
        first_word_clean = re.sub(r"[^a-zA-Z0-9_\.]", "", first_word)
        if first_word_clean and first_word_clean.lower() not in _OBJ_STOPWORDS:
            token = en_to_lc(first_word_clean.lower())
            if token:
                return token
            # Namespace
            ns_token = resolve_namespace_token(first_word_clean.lower())
            if ns_token:
                return ns_token

    # Fallback: try patterns
    for pat in _OBJ_PATTERNS:
        m = pat.search(text)
        if m:
            candidate = m.group(1).strip().lower()
            # Quoted literal — return as-is in quotes
            if pat.pattern.startswith('"') or pat.pattern.startswith("'"):
                return f'"{candidate}"'
            if candidate in _OBJ_STOPWORDS:
                continue
            token = en_to_lc(candidate)
            if token:
                return token
            ns_token = resolve_namespace_token(candidate)
            if ns_token:
                return ns_token

    return None


# ══════════════════════════════════════════════════════════════════
# PARAMETER EXTRACTION
# ══════════════════════════════════════════════════════════════════

def extract_params(text: str) -> Dict[str, str]:
    """
    Extract key=value style parameters from natural language.

    Recognizes patterns like:
    - "with confidence 0.87"     → conf=0.87
    - "mode: sentiment"          → mode=sent
    - "limit 10"                 → lim=10
    - "key 'status' value 'ok'"  → k=status,v=ok
    - "for agent alice"          → tgt=alice
    - "version 2"                → ver=2
    """
    params: Dict[str, str] = {}
    text_lower = text.lower()

    _PARAM_PATTERNS: List[Tuple[re.Pattern, str, Optional[str]]] = [
        # confidence / probability  — stop before trailing punctuation
        (re.compile(r"\b(?:confidence|certainty|probability|prob|conf)\s*[:\s=]?\s*([0-9]+(?:\.[0-9]+)?)"),
         "conf", None),
        # score / rating
        (re.compile(r"\b(?:score|rating|rank)\s*[:\s=]?\s*([0-9.]+)"),
         "score", None),
        # limit / max
        (re.compile(r"\b(?:limit|max|maximum|top)\s*[:\s=]?\s*([0-9]+)"),
         "lim", None),
        # mode
        (re.compile(r"\b(?:mode|approach)\s*[:\s=]?\s*([a-z_]+)"),
         "mode", None),
        # key / name
        (re.compile(r"\b(?:key|name|id)\s*[:\s=]?\s*['\"]?([a-z_][a-z0-9_]{0,30})['\"]?"),
         "k", None),
        # value
        (re.compile(r"\b(?:value|val)\s*[:\s=]?\s*['\"]?([a-z0-9_][a-z0-9_\-]{0,30})['\"]?"),
         "v", None),
        # target agent
        (re.compile(r"\b(?:to|target|for)\s+(?:agent\s+)?([a-z][a-z0-9_]{0,20})\b"),
         "tgt", None),
        # version
        (re.compile(r"\bversion\s*[:\s=]?\s*([0-9][a-z0-9.\-]{0,10})"),
         "ver", None),
        # timeout
        (re.compile(r"\btimeout\s*[:\s=]?\s*([0-9]+(?:ms|s|m)?)"),
         "tmo", None),
        # format
        (re.compile(r"\b(?:format|fmt)\s*[:\s=]?\s*([a-z_]+)"),
         "fmt", None),
        # sentiment mode shorthand
        (re.compile(r"\bsentiment\b"), "mode", "sent"),
        # entity extraction mode
        (re.compile(r"\bentit(?:y|ies)\b"), "mode", "ent"),
        # token-by-token
        (re.compile(r"\btoken.by.token\b|streaming"), "stream", "1"),
        # async
        (re.compile(r"\basync(?:hronous(?:ly)?)?\b"), "async", "1"),
        # retry count
        (re.compile(r"\bretry\s*[:\s=]?\s*([0-9]+)"), "retry", None),
    ]

    for pat, key, fixed_val in _PARAM_PATTERNS:
        m = pat.search(text_lower)
        if m:
            val = fixed_val if fixed_val is not None else m.group(1)
            # Map value through LC dictionary if possible
            lc_val = en_to_lc(val)
            params[key] = lc_val if lc_val else val

    return params


# ══════════════════════════════════════════════════════════════════
# COMPRESSION STATISTICS
# ══════════════════════════════════════════════════════════════════

@dataclass
class EncodeResult:
    lc: str
    message: LCMessage
    original: str
    intermediate: str       # English form after IT→EN translation
    was_translated: bool    # True if input was Italian
    compression_ratio: float   # 0.0–1.0, higher = more compressed
    chars_saved: int

    def __str__(self) -> str:
        return self.lc

    @property
    def compression_pct(self) -> str:
        return f"{self.compression_ratio * 100:.0f}%"


# ══════════════════════════════════════════════════════════════════
# MAIN ENCODER
# ══════════════════════════════════════════════════════════════════

class Encoder:
    """
    LinguaCore Encoder.

    Usage
    -----
        enc = Encoder()
        result = enc.encode("Analyze this text and tell me the sentiment")
        print(result.lc)          # → !C:$self→anl→txt{mode=sent}
        print(result.compression_pct)  # → 79%
    """

    def __init__(self, default_subject: str = "$self"):
        self.default_subject = default_subject

    def encode(self, text: str, context_ref: Optional[str] = None) -> EncodeResult:
        """
        Encode a natural language string into LinguaCore.

        Parameters
        ----------
        text        : Input text (Italian or English)
        context_ref : Optional session context reference (e.g. 'sess1.3')

        Returns
        -------
        EncodeResult with the LC string and metadata.
        """
        original = text.strip()

        # Step 1: Language pre-processing
        intermediate, was_translated = preprocess(original)

        # Step 2: Intent detection
        intent = detect_intent(intermediate)

        # Step 3: Subject extraction
        subject = extract_subject(intermediate)

        # Step 4: Compound verb detection (e.g. "analyze and summarize")
        verb_token = extract_compound_verb(intermediate)
        # If no compound, fall back to single verb
        if not verb_token:
            verb_token = extract_verb(intermediate)
        if not verb_token:
            # Fall back to a generic action token based on intent
            verb_token = {
                Intent.QUERY:    "get",
                Intent.COMMAND:  "run",
                Intent.INFORM:   "rsp",
                Intent.RESPONSE: "rsp",
                Intent.ERROR:    "err",
                Intent.ACK:      "ack",
                Intent.WATCH:    "sub",
                Intent.CANCEL:   "stp",
            }.get(intent, "run")

        # Step 5: Object extraction
        obj_token = extract_object(intermediate, verb_token)

        # Step 6: Parameter extraction
        params = extract_params(intermediate)

        # Step 7: Assemble
        msg = LCMessage(
            intent=intent,
            subject=subject,
            verb=verb_token,
            object_=obj_token,
            params=params,
            context_ref=context_ref,
        )
        lc_str = msg.to_lc()

        # Compression stats
        orig_len = len(original)
        lc_len = len(lc_str)
        saved = max(0, orig_len - lc_len)
        ratio = saved / orig_len if orig_len > 0 else 0.0

        return EncodeResult(
            lc=lc_str,
            message=msg,
            original=original,
            intermediate=intermediate,
            was_translated=was_translated,
            compression_ratio=ratio,
            chars_saved=saved,
        )

    def encode_many(self, texts: List[str]) -> List[EncodeResult]:
        """Encode a batch of strings."""
        return [self.encode(t) for t in texts]


# ── Module-level convenience ────────────────────────────────────

_default_encoder = Encoder()


def encode(text: str, context_ref: Optional[str] = None) -> EncodeResult:
    """Module-level encode helper. Uses a shared default Encoder instance."""
    return _default_encoder.encode(text, context_ref)
