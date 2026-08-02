# Contributing to LinguaCore

Thank you for your interest in contributing. LinguaCore aims to become an open standard — every contribution matters.

---

## Ways to contribute

- **Report bugs** — open an issue with a minimal reproduction
- **Improve the dictionary** — add synonyms or new tokens (see §Vocabulary)
- **Add namespace vocabularies** — domain-specific token sets (medical, legal, finance, etc.)
- **Write tests** — more coverage is always welcome
- **Implement LC in another language** — Go, Rust, JavaScript, etc.
- **Improve the spec** — clarify ambiguities in `SPEC.md`

---

## Development setup

```bash
git clone https://github.com/YOUR_USERNAME/linguacore
cd linguacore
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Run tests:
```bash
python -m pytest tests/ -v
```

Run the CLI:
```bash
python -m lingua_core.cli
```

---

## Adding vocabulary

The dictionary lives in [`lingua_core/dictionary.py`](lingua_core/dictionary.py).

To add a new verb synonym (without creating a new token):
```python
# In _VERB_ENTRIES, add your synonym to the existing tuple
(("analyze", "analyse", "examine", "inspect", "YOUR_NEW_SYNONYM"), "anl"),
```

To propose a **new core token**, open an issue first — core tokens are part of the frozen spec and require broader discussion.

To add a **namespace**, register it in `NAMESPACE_REGISTRY` or at runtime:
```python
from lingua_core import register_namespace
register_namespace("bio", {"gene": "bio.gene", "protein": "bio.prot"})
```

---

## Adding Italian (or other language) translations

The Italian→English pre-translator is in [`lingua_core/translator.py`](lingua_core/translator.py).

Add entries to `IT_TO_EN`:
```python
"tua_parola_italiana": "english_equivalent",
```

For other languages, add a new `XX_TO_EN` dictionary following the same pattern and register it in `preprocess()`.

---

## Coding standards

- Python 3.10+
- Type hints on all public functions
- Docstrings on all public classes and functions
- No external dependencies in the core library (pure stdlib only)
- Every new feature needs at least 3 tests

---

## Spec changes

Changes to `SPEC.md` (grammar, intent codes, core vocabulary) follow this process:

1. Open a GitHub issue tagged `[spec]` describing the proposed change
2. Discussion period: minimum 7 days
3. If consensus is reached, a PR is opened and reviewed
4. Core vocabulary additions require at least 2 approvals

**Breaking changes** (grammar changes, token removals) require a major version bump and a deprecation period of at least one minor version.

---

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
