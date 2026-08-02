"""
LinguaCore Public Benchmark
============================
Runs a reproducible compression benchmark on 60 sentences
(English + Italian + compound frames) and prints a full report.

Usage:
    python examples/benchmark.py
    python examples/benchmark.py --csv     # output as CSV
    python examples/benchmark.py --json    # output as JSON
"""

from __future__ import annotations
import sys
import json
import time

from lingua_core import encode, decode

# ── Benchmark dataset ─────────────────────────────────────────────

DATASET = {
    "queries": [
        "What is the current status of all connected agents?",
        "Can you analyze this text and tell me the sentiment?",
        "How many active streams are running right now?",
        "What is the confidence score of the last analysis?",
        "Could you show me the contents of the shared memory?",
        "Which agents are currently idle?",
        "What is the version of the current configuration?",
        "How do I register a new agent with the kernel?",
        "Can you search for documents about machine learning?",
        "What is the error rate in the last 100 requests?",
    ],
    "commands": [
        "Analyze this text and extract all named entities.",
        "Generate a summary of the document with a limit of 100 words.",
        "Send a broadcast message to all agents: session starting.",
        "Stop the current stream immediately.",
        "Set the memory key 'status' to value 'running'.",
        "Start streaming the analysis results token by token.",
        "Delete all cached data and flush the buffer.",
        "Update the configuration with the new settings.",
        "Classify this image and return the top 5 categories.",
        "Translate the following text from Italian to English.",
        "Monitor the agent and notify me on state changes.",
        "Authenticate the user with the provided credentials.",
        "Create a new agent instance with analysis capabilities.",
        "Format the output as JSON and send it to the client.",
        "Search for all documents containing the keyword 'error'.",
    ],
    "informs": [
        "I have completed the text analysis successfully.",
        "The system is currently processing 3 active streams.",
        "I am now connected to the kernel WebSocket server.",
        "The shared memory has been updated with the new values.",
        "Agent worker-1 has disconnected unexpectedly.",
        "The analysis result is positive with confidence 0.92.",
        "I have registered 5 new agents in the last minute.",
        "The queue currently has 15 pending tasks.",
        "The stream was interrupted after 47 tokens.",
        "The database connection has been restored.",
    ],
    "responses": [
        "The result of the sentiment analysis is positive with confidence 0.87.",
        "Here is the current status: all 8 agents are active.",
        "The analysis is complete. Result: neutral sentiment.",
        "The requested data has been retrieved from memory.",
        "Completed: 1247 tokens processed in 2.3 seconds.",
    ],
    "errors": [
        "Error: failed to connect to the database server.",
        "The stream failed due to a timeout after 30 seconds.",
        "Cannot process the request: insufficient permissions.",
        "Error: the agent worker-3 is not found in the registry.",
        "Authentication failed: invalid credentials provided.",
    ],
    "italian": [
        "Analizza questo testo e dimmi il sentimento.",
        "Ferma lo stream corrente immediatamente.",
        "Invia un broadcast a tutti gli agenti: sessione terminata.",
        "Qual è lo stato di tutti gli agenti connessi?",
        "Imposta la chiave nella memoria condivisa con valore running.",
        "Ho completato l'analisi con confidenza 0.91.",
        "Genera un riassunto del documento con limite 50 parole.",
        "Monitora tutti gli agenti e notificami sui cambiamenti.",
        "Connettiti al server e registra il nuovo agente.",
        "Classifica questa immagine e restituisci le categorie.",
    ],
    "compound": [
        "Analyze and summarize the text for sentiment.",
        "Extract and translate the document content.",
        "Classify and log the results to the database.",
        "Generate and send the report to all agents.",
        "Search and filter the results by confidence score.",
    ],
}


def run_benchmark(output_format: str = "table") -> dict:
    results = {}
    all_ratios = []
    all_times = []
    grand_orig = 0
    grand_lc = 0

    for category, sentences in DATASET.items():
        cat_ratios = []
        cat_results = []

        for sentence in sentences:
            t0 = time.perf_counter()
            r = encode(sentence)
            elapsed_ms = (time.perf_counter() - t0) * 1000

            cat_ratios.append(r.compression_ratio)
            all_ratios.append(r.compression_ratio)
            all_times.append(elapsed_ms)
            grand_orig += len(r.original)
            grand_lc += len(r.lc)

            cat_results.append({
                "input": r.original,
                "lc": r.lc,
                "compression": r.compression_pct,
                "chars_saved": r.chars_saved,
                "was_translated": r.was_translated,
                "encode_ms": round(elapsed_ms, 3),
            })

        avg = sum(cat_ratios) / len(cat_ratios) * 100
        results[category] = {
            "count": len(sentences),
            "avg_compression": round(avg, 1),
            "min_compression": round(min(cat_ratios) * 100, 1),
            "max_compression": round(max(cat_ratios) * 100, 1),
            "sentences": cat_results,
        }

    overall = (grand_orig - grand_lc) / grand_orig * 100
    summary = {
        "total_sentences": sum(len(v) for v in DATASET.values()),
        "total_input_chars": grand_orig,
        "total_lc_chars": grand_lc,
        "chars_saved": grand_orig - grand_lc,
        "overall_compression": round(overall, 1),
        "avg_encode_ms": round(sum(all_times) / len(all_times), 3),
        "max_encode_ms": round(max(all_times), 3),
        "categories": results,
    }
    return summary


def print_table(summary: dict) -> None:
    print("\n" + "=" * 70)
    print("  LINGUACORE v1.0 — Public Benchmark Report")
    print("=" * 70)

    print(f"\n  {'Category':<16} {'Count':>5}  {'Avg':>6}  {'Min':>6}  {'Max':>6}")
    print(f"  {'-'*16}  {'-'*5}  {'-'*6}  {'-'*6}  {'-'*6}")

    for cat, data in summary["categories"].items():
        print(f"  {cat:<16} {data['count']:>5}  "
              f"{data['avg_compression']:>5.1f}%  "
              f"{data['min_compression']:>5.1f}%  "
              f"{data['max_compression']:>5.1f}%")

    print(f"\n  {'─' * 68}")
    print(f"  Total sentences:    {summary['total_sentences']}")
    print(f"  Input chars:        {summary['total_input_chars']}")
    print(f"  LC chars:           {summary['total_lc_chars']}")
    print(f"  Chars saved:        {summary['chars_saved']}")
    print(f"  Overall compression: {summary['overall_compression']}%")
    print(f"  Avg encode time:    {summary['avg_encode_ms']}ms")
    print(f"  Max encode time:    {summary['max_encode_ms']}ms")
    print("=" * 70)

    print("\n  SAMPLE ENCODINGS\n")
    samples = [
        ("queries",   0),
        ("commands",  0),
        ("italian",   0),
        ("compound",  0),
        ("errors",    0),
    ]
    for cat, idx in samples:
        s = summary["categories"][cat]["sentences"][idx]
        flag = "🇮🇹" if s["was_translated"] else "🇬🇧"
        print(f"  {flag} {s['input']}")
        print(f"     → {s['lc']}  ({s['compression']} saved)")
        print()
    print("=" * 70 + "\n")


if __name__ == "__main__":
    fmt = "table"
    if "--csv" in sys.argv:
        fmt = "csv"
    elif "--json" in sys.argv:
        fmt = "json"

    summary = run_benchmark()

    if fmt == "json":
        print(json.dumps(summary, indent=2))
    elif fmt == "csv":
        print("category,input,lc,compression_pct,chars_saved,encode_ms,was_translated")
        for cat, data in summary["categories"].items():
            for s in data["sentences"]:
                print(f"{cat},{s['input']!r},{s['lc']!r},"
                      f"{s['compression']},{s['chars_saved']},"
                      f"{s['encode_ms']},{s['was_translated']}")
    else:
        print_table(summary)
