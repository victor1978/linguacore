"""
LinguaCore Agent Session Simulation
=====================================
Simulates a two-agent conversation entirely in LinguaCore.
Shows how LC dramatically reduces message overhead.
"""

from lingua_core import encode, decode, SessionContext, build, Intent

# Two agents: orchestrator and analyst
sess = SessionContext("agent-demo")

print("=" * 70)
print("  LinguaCore — Agent Session Simulation")
print("  Orchestrator ←→ Analyst")
print("=" * 70)

# Simulate a 10-turn conversation
conversation = [
    ("orchestrator", "Analyze the text document and extract named entities."),
    ("analyst",      "I have received the task. Starting analysis now."),
    ("orchestrator", "What is the current status of the analysis?"),
    ("analyst",      "The analysis is running. Processed 340 tokens so far."),
    ("orchestrator", "Classify the extracted entities and return confidence scores."),
    ("analyst",      "Classification complete. Result: positive with confidence 0.91."),
    ("orchestrator", "Generate a summary of the results with limit 50 words."),
    ("analyst",      "Summary generated and stored in shared memory key 'result'."),
    ("orchestrator", "Stop the stream and send the final result to all agents."),
    ("analyst",      "Acknowledged. Stream stopped. Broadcast sent to all agents."),
]

total_nl_chars = 0
total_lc_chars = 0

for agent, message in conversation:
    r = encode(message)
    ctx = sess.add(r.lc, r.original)
    total_nl_chars += len(r.original)
    total_lc_chars += len(r.lc)

    print(f"\n  [{agent.upper()}]")
    print(f"  NL → \"{r.original}\"")
    print(f"  LC → {r.lc}")
    print(f"  EN ← {decode(r.lc).english}")
    print(f"       {r.compression_pct} saved  [ref: {ctx}]")

overall = (total_nl_chars - total_lc_chars) / total_nl_chars * 100
print(f"\n{'=' * 70}")
print(f"  10-turn session compression: {overall:.1f}%")
print(f"  Characters: {total_nl_chars} NL → {total_lc_chars} LC ({total_nl_chars-total_lc_chars} saved)")
print("=" * 70)
