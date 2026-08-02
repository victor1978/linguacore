"""
LinguaCore Basic Usage Example
================================
Shows encoding, decoding, and session tracking in 20 lines.
"""

from lingua_core import encode, decode, SessionContext

# Create a session
session = SessionContext("demo")

# Sample conversations
inputs = [
    # English
    "Can you analyze this text and tell me the sentiment?",
    "Analyze the text for sentiment analysis.",
    "The result is positive with confidence 0.92.",
    "Stop the current stream immediately.",
    "Set the memory key 'status' to value 'running'.",
    # Italian
    "Analizza questo testo e dimmi il sentimento.",
    "Ferma lo stream corrente immediatamente.",
    "Qual è lo stato di tutti gli agenti?",
]

print("=" * 70)
print("  LinguaCore — Basic Encoding Demo")
print("=" * 70)

total_in = 0
total_lc = 0

for text in inputs:
    r = encode(text)
    total_in += len(r.original)
    total_lc += len(r.lc)
    ctx_ref = session.add(r.lc, r.original)

    lang = "🇮🇹" if r.was_translated else "🇬🇧"
    print(f"\n{lang} Input:   {r.original}")
    if r.was_translated:
        print(f"   EN:      {r.intermediate}")
    print(f"   LC:      {r.lc}")
    print(f"   Decode:  {decode(r.lc).english}")
    print(f"   Saved:   {r.compression_pct} ({r.chars_saved} chars)  [ctx: {ctx_ref}]")

overall = (total_in - total_lc) / total_in * 100
print(f"\n{'=' * 70}")
print(f"  Session: {len(inputs)} turns | Overall compression: {overall:.1f}%")
print(f"  Total input: {total_in} chars → LC: {total_lc} chars ({total_in-total_lc} saved)")
print("=" * 70)
