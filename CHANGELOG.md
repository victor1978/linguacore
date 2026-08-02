# Changelog

All notable changes to LinguaCore are documented here.
Format: [Semantic Versioning](https://semver.org/)

---

## [1.0.0] — 2026-07-31

### Added
- Core grammar: `Intent` enum (8 codes), `LCMessage` dataclass, BNF parser and serializer
- Compound frames: multiple verbs joined by `+` (e.g. `anl+smr`)
- `verbs` property and `is_compound` flag on `LCMessage`
- Bidirectional vocabulary: ~500 English ↔ LC tokens across verbs, nouns, modifiers
- Extensible namespace registry (`med.`, `fin.`, `leg.`, `ops.`)
- Italian → English pre-processor with auto-language detection
- Rule-based encoder pipeline (no LLM required):
  - Intent detection (8 intent patterns)
  - Subject extraction (`$self`, `$all`, `$sys`, `$usr`, `$<id>`)
  - Single and compound verb extraction
  - Object extraction with LC token lookup
  - Parameter extraction (conf, score, lim, mode, k, v, tgt, ver, tmo, fmt, async, retry)
- Template-based decoder: LC → natural English
- `SessionContext` and `SessionManager` for turn history and compression tracking
- Interactive CLI (`python -m lingua_core.cli`) with encode/decode/bench/stats/dict/history commands
- 95 unit tests (encoder, decoder, round-trip, compression guarantees, session)
- Example scripts: `basic_encode.py`, `agent_session.py`
- Formal language specification: `SPEC.md`
- MIT License

### Compression benchmarks (reference implementation)
- Average: **59%** character reduction
- Range: 39%–77% depending on message type
- Italian input: 39%–70% (includes IT→EN translation overhead)
