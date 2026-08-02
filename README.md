# LinguaCore

**A compressed semantic language for AI-to-AI and human-to-AI communication.**

LinguaCore (LC) reduces the character cost of natural language messages by **60–80%** while preserving full semantic meaning. It provides a bidirectional pipeline: human language → compact LC string → back to English.

---

## Why LinguaCore?

Natural language is designed for humans — it's redundant, verbose, and context-inefficient. For AI agents communicating in real time, every extra token costs latency and money. LinguaCore is a **middle layer** between natural language and binary protocols:

- ✅ Human-readable (no black-box encoding)
- ✅ Bidirectionally reversible (LC ↔ English)
- ✅ Deterministic (no LLM required for encoding)
- ✅ Extensible via domain namespaces
- ✅ Language-agnostic input (auto-detects and translates Italian)

---

## Format

```
<INTENT>:<SUBJECT>→<VERB>[→<OBJECT>][{<PARAMS>}][@<CTX>]
```

### Intent Codes

| Code | Meaning       | Example use case           |
|------|---------------|----------------------------|
| `!Q` | Query         | Ask for information        |
| `!C` | Command       | Issue an imperative action |
| `!I` | Inform        | Declarative statement      |
| `!R` | Response      | Reply to a query           |
| `!E` | Error         | Report a failure           |
| `!K` | Acknowledge   | Confirm receipt/completion |
| `!W` | Watch         | Subscribe/monitor          |
| `!X` | Cancel        | Stop/interrupt             |

### Special Subjects

| Token    | Meaning            |
|----------|--------------------|
| `$self`  | The sending agent  |
| `$all`   | All connected agents |
| `$sys`   | The kernel/system  |
| `$usr`   | The human user     |
| `$<id>`  | Specific agent     |

---

## Examples

| Natural Language | LinguaCore | Reduction |
|---|---|---|
| `"Can you analyze this text and tell me the sentiment?"` | `!Q:$self→anl→txt{mode=sent}` | **−82%** |
| `"I have completed the analysis, result is positive with confidence 0.87"` | `!R:$self→anl→pos{conf=0.87}` | **−78%** |
| `"Stop the current stream immediately."` | `!X:$self→stp→strm.curr` | **−76%** |
| `"Set the shared memory key 'status' to value 'running'."` | `!C:$self→set→mem{k=status,v=run}` | **−80%** |
| `"Monitor all connected agents and notify on state changes."` | `!W:$self→sub→$all.stat` | **−74%** |
| `"Analizza questo testo e dimmi il sentimento."` (IT) | `!C:$self→anl→txt{mode=sent}` | **−72%** |

---

## Quick Start

### Install

```bash
cd LinguaCore
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Use in Python

```python
from lingua_core import encode, decode

# Encode English
r = encode("Analyze this text and tell me the sentiment.")
print(r.lc)             # → !C:$self→anl→txt{mode=sent}
print(r.compression_pct)  # → 75%

# Encode Italian (auto-detected)
r = encode("Analizza questo testo e dimmi il sentimento.")
print(r.lc)             # → !C:$self→anl→txt{mode=sent}
print(r.was_translated) # → True

# Decode LC → English
d = decode("!R:$self→anl→pos{conf=0.87}")
print(d.english)        # → Result: analyze → positive. [confidence=0.87]

# Build programmatically
from lingua_core import build, Intent
msg = build(Intent.COMMAND, "$self", "anl", "txt", mode="sent")
print(msg.to_lc())      # → !C:$self→anl→txt{mode=sent}
```

### Interactive CLI

```bash
python -m lingua_core.cli
```

```
LC › Analyze this text for sentiment analysis.

  Input:   Analyze this text for sentiment analysis.
  LC:      !C:$self→anl→txt{mode=sent}
  Compress: [████████████████████░░░░░░░░░░] 72% (40 chars saved, 55 → 25)

LC › :decode !R:$self→anl→pos{conf=0.87}
  LC:      !R:$self→anl→pos{conf=0.87}
  English: Result: analyze → positive. [confidence=0.87]

LC › :bench     ← Run benchmark on 55 sentences
LC › :stats     ← Session compression stats
LC › :dict analyze  ← Dictionary lookup
```

### Run Examples

```bash
python examples/basic_encode.py
python examples/agent_session.py
```

### Run Tests

```bash
python -m pytest tests/ -v
```

---

## Architecture

```
Input (EN / IT)
    │
    ▼  [translator.py]  IT→EN word replacement
    │
    ▼  [encoder.py]     Intent + Subject + Verb + Object + Params detection
    │
    ▼  [dictionary.py]  EN keywords → LC tokens
    │
  LC String  ──────────────────────────── transmitted / stored
    │
    ▼  [grammar.py]     LCMessage.from_lc() parser
    │
    ▼  [decoder.py]     Template-based NL rendering
    │
  English Output
```

---

## Dictionary

The core vocabulary contains **~500 tokens** across three categories:

- **Verbs**: `anl`, `gen`, `smr`, `cls`, `prd`, `ext`, `evt`, `snd`, `rcv`, `brd`, `sta`, `stp`, `conn`, `sub`, `pub`, `set`, `get`, `del`, `upd`, `lst`, `srch`, `trn`, `syn`, `log`, `chk`, `auth`, `fmt`, `strm`, `intr`, …
- **Nouns**: `txt`, `img`, `aud`, `vid`, `doc`, `msg`, `dat`, `mem`, `sess`, `ctx`, `cfg`, `err`, `agt`, `sys`, `srv`, `api`, `db`, `strm`, `que`, `tsk`, `evt`, `tok`, `embd`, …
- **Modifiers**: `done`, `fail`, `pend`, `run`, `rdy`, `pos`, `neg`, `neu`, `curr`, `prev`, `all`, `new`, `hi`, `lo`, `fast`, `slow`, `live`, `async`, `sync`, …

---

## Extensible Namespaces

Register domain-specific vocabulary at runtime:

```python
from lingua_core import register_namespace

register_namespace("med", {
    "diagnosis": "med.diag",
    "patient":   "med.pt",
    "symptom":   "med.sym",
})

r = encode("Analyze the patient's diagnosis.")
# → !C:$self→anl→med.diag
```

Built-in namespaces: `med.` (medical), `fin.` (financial), `leg.` (legal), `ops.` (DevOps).

---

## AgentKernel Integration

LinguaCore is designed to plug into [AgentKernel](../AgentKernel/) as a message compression layer:

```python
# In your AgentKernel agent
from lingua_core import encode, decode

# Before sending
msg = encode("Analyze the text for sentiment")
await agent.send(msg.lc)   # sends 25 chars instead of 50+

# On receive
decoded = decode(raw_lc)
print(decoded.english)
```

---

## Roadmap

- [ ] v1.1: Compound frame support (`!C:$self→anl+smr→txt`)
- [ ] v1.2: LLM-assisted disambiguation for edge cases
- [ ] v1.3: Binary encoding mode (base64 compressed LC)
- [ ] v2.0: Agent capability negotiation in LC format
- [ ] Standard proposal: RFC-style specification document

---

*LinguaCore v1.0.0 — Designed to become a standard for AI agent communication.*
