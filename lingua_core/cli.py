"""
LinguaCore Interactive CLI
===========================
A rich terminal interface to test the LinguaCore encoder/decoder.

Usage
-----
    python -m lingua_core.cli

Features
--------
  - Type any English or Italian sentence → see LC output
  - See compression stats (chars saved, %)
  - Decode any LC string back to English
  - Show session history
  - Run built-in benchmark suite
  - Namespace management
"""

from __future__ import annotations

import os
import sys
import time


# ── Color helpers (no external deps) ─────────────────────────────

class C:
    """ANSI color codes."""
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    DIM    = "\033[2m"
    RED    = "\033[91m"
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    BLUE   = "\033[94m"
    MAGENTA= "\033[95m"
    CYAN   = "\033[96m"
    WHITE  = "\033[97m"
    BG_DARK= "\033[48;5;235m"

def bold(s: str) -> str:    return f"{C.BOLD}{s}{C.RESET}"
def dim(s: str) -> str:     return f"{C.DIM}{s}{C.RESET}"
def green(s: str) -> str:   return f"{C.GREEN}{s}{C.RESET}"
def yellow(s: str) -> str:  return f"{C.YELLOW}{s}{C.RESET}"
def cyan(s: str) -> str:    return f"{C.CYAN}{s}{C.RESET}"
def magenta(s: str) -> str: return f"{C.MAGENTA}{s}{C.RESET}"
def red(s: str) -> str:     return f"{C.RED}{s}{C.RESET}"
def blue(s: str) -> str:    return f"{C.BLUE}{s}{C.RESET}"


# ── Banner ────────────────────────────────────────────────────────

BANNER = f"""
{C.CYAN}{C.BOLD}
 ██╗     ██╗███╗   ██╗ ██████╗ ██╗   ██╗ █████╗  ██████╗ ██████╗ ██████╗ ███████╗
 ██║     ██║████╗  ██║██╔════╝ ██║   ██║██╔══██╗██╔════╝██╔═══██╗██╔══██╗██╔════╝
 ██║     ██║██╔██╗ ██║██║  ███╗██║   ██║███████║██║     ██║   ██║██████╔╝█████╗  
 ██║     ██║██║╚██╗██║██║   ██║██║   ██║██╔══██║██║     ██║   ██║██╔══██╗██╔══╝  
 ███████╗██║██║ ╚████║╚██████╔╝╚██████╔╝██║  ██║╚██████╗╚██████╔╝██║  ██║███████╗
 ╚══════╝╚═╝╚═╝  ╚═══╝ ╚═════╝  ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝
{C.RESET}{C.DIM} Compressed Semantic Language for AI Communication  •  v1.0.0{C.RESET}
"""

HELP_TEXT = f"""
{bold('Commands')}
  {cyan(':encode <text>')}   Encode English/Italian → LC  {dim('(default mode)')}
  {cyan(':decode <lc>')}     Decode LC string → English
  {cyan(':history')}         Show session turn history
  {cyan(':stats')}           Show session compression stats
  {cyan(':bench')}           Run built-in benchmark (50 sentences)
  {cyan(':dict <word>')}     Look up a word in the LC dictionary
  {cyan(':ns list')}         List registered namespaces
  {cyan(':clear')}           Clear screen
  {cyan(':help')}            Show this help
  {cyan(':quit')} / {cyan(':q')}    Exit

{bold('Quick encode')} — just type any sentence and press Enter
"""


# ── Benchmark sentences ───────────────────────────────────────────

BENCHMARK_SENTENCES = [
    # Queries
    "What is the current status of all connected agents?",
    "Can you analyze this text and tell me the sentiment?",
    "How many active streams are running right now?",
    "What is the confidence score of the last analysis?",
    "Could you show me the contents of the shared memory?",
    "What is the error rate in the last 100 requests?",
    "How do I register a new agent with the kernel?",
    "Which agents are currently idle?",
    "What is the version of the current configuration?",
    "Can you search for documents about machine learning?",

    # Commands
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
    "Monitor the agent 'worker-1' and notify me on state changes.",
    "Authenticate the user with the provided credentials.",
    "Compress the dataset and save it to the database.",
    "Format the output as JSON and send it to the client.",
    "Create a new agent instance with analysis capabilities.",

    # Informs
    "I have completed the text analysis successfully.",
    "The system is currently processing 3 active streams.",
    "I am now connected to the kernel WebSocket server.",
    "The shared memory has been updated with the new values.",
    "Agent 'alice' has disconnected unexpectedly.",
    "The analysis result is positive with confidence 0.92.",
    "I have registered 5 new agents in the last minute.",
    "The queue currently has 15 pending tasks.",
    "The stream was interrupted after 47 tokens.",
    "The database connection has been restored.",

    # Responses
    "The result of the sentiment analysis is positive with confidence 0.87.",
    "Here is the current status: all 8 agents are active.",
    "The analysis is complete. Result: neutral sentiment.",
    "The requested data has been retrieved from memory.",
    "Completed: 1247 tokens processed in 2.3 seconds.",

    # Errors
    "Error: failed to connect to the database server.",
    "The stream failed due to a timeout after 30 seconds.",
    "Cannot process the request: insufficient permissions.",
    "Error: the agent 'worker-3' is not found in the registry.",
    "Authentication failed: invalid credentials provided.",

    # Cancellations / Watch
    "Stop all active streams immediately.",
    "Cancel the pending analysis job.",
    "Monitor the memory key 'status' and notify on changes.",
    "Watch for any new agent connections in real time.",
    "Subscribe to error events from all agents.",
]

BENCHMARK_ITALIAN = [
    "Analizza questo testo e dimmi il sentimento.",
    "Ferma lo stream corrente immediatamente.",
    "Invia un broadcast a tutti gli agenti: sessione terminata.",
    "Qual è lo stato di tutti gli agenti connessi?",
    "Imposta la chiave 'status' nella memoria condivisa con valore 'running'.",
]


# ── CLI logic ─────────────────────────────────────────────────────

def run_cli() -> None:
    from lingua_core import encode, decode, en_to_lc, lc_to_en
    from lingua_core.context import SessionContext
    from lingua_core.dictionary import NAMESPACE_REGISTRY

    session = SessionContext("cli-session")

    print(BANNER)
    print(f"  {dim('Type a sentence to encode, or a command. Type :help for help.')}\n")

    def print_encode_result(result) -> None:
        """Pretty-print an EncodeResult."""
        print()
        if result.was_translated:
            print(f"  {dim('IT→EN:')} {dim(result.intermediate)}")
        print(f"  {bold('Input:')}   {result.original}")
        print(f"  {bold(cyan('LC:'))}      {green(bold(result.lc))}")
        print(f"  {bold('English:')} {result.message.intent.label} | "
              f"subj={magenta(result.message.subject)} "
              f"verb={cyan(result.message.verb)}"
              + (f" obj={yellow(result.message.object_)}" if result.message.object_ else "")
              + (f" params={result.message.params}" if result.message.params else ""))
        bar_width = 30
        filled = int(result.compression_ratio * bar_width)
        bar = green("█" * filled) + dim("░" * (bar_width - filled))
        print(f"  {bold('Compress:')} [{bar}] {green(result.compression_pct)} "
              f"({result.chars_saved} chars saved, "
              f"{len(result.original)} → {len(result.lc)})")
        print()

    def run_benchmark() -> None:
        from lingua_core import encode
        all_sentences = BENCHMARK_SENTENCES + BENCHMARK_ITALIAN
        print(f"\n  {bold('Running benchmark on')} {len(all_sentences)} {bold('sentences...')}\n")

        total_orig = 0
        total_lc = 0
        times = []

        for i, sentence in enumerate(all_sentences):
            t0 = time.perf_counter()
            r = encode(sentence)
            elapsed = (time.perf_counter() - t0) * 1000
            times.append(elapsed)
            total_orig += len(r.original)
            total_lc += len(r.lc)
            lang_flag = "🇮🇹" if r.was_translated else "🇬🇧"
            print(f"  {dim(f'{i+1:3}.')} {lang_flag} {r.original[:50]:<50} "
                  f"→ {green(r.lc[:30])} {dim(r.compression_pct)}")

        overall_pct = (total_orig - total_lc) / total_orig * 100
        avg_time = sum(times) / len(times)

        print(f"\n  {'─'*70}")
        print(f"  {bold('RESULTS')}")
        print(f"  Total input chars:  {total_orig}")
        print(f"  Total LC chars:     {total_lc}")
        print(f"  {bold('Overall compression:')} {green(bold(f'{overall_pct:.1f}%'))}")
        print(f"  Avg encode time:    {avg_time:.2f}ms per sentence")
        print(f"  {'─'*70}\n")

    while True:
        try:
            line = input(f"{cyan('LC')} {dim('›')} ").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{dim('Goodbye.')}\n")
            break

        if not line:
            continue

        # ── Commands ──────────────────────────────────────────────

        if line.startswith(":"):
            parts = line[1:].split(maxsplit=1)
            cmd = parts[0].lower()
            arg = parts[1] if len(parts) > 1 else ""

            if cmd in ("q", "quit", "exit"):
                print(f"\n{dim('Goodbye.')}\n")
                break

            elif cmd == "help":
                print(HELP_TEXT)

            elif cmd == "clear":
                os.system("clear" if os.name != "nt" else "cls")
                print(BANNER)

            elif cmd == "decode":
                if not arg:
                    print(red("  Usage: :decode <lc_string>"))
                    continue
                from lingua_core import decode
                r = decode(arg)
                print(f"\n  {bold('LC:')}      {cyan(arg)}")
                print(f"  {bold('English:')} {green(r.english)}\n")

            elif cmd == "encode":
                if not arg:
                    print(red("  Usage: :encode <text>"))
                    continue
                r = encode(arg)
                print_encode_result(r)
                session.add(r.lc, r.original)

            elif cmd == "history":
                if not session.turns:
                    print(f"  {dim('No turns yet.')}\n")
                else:
                    print(f"\n  {bold('Session history')} ({session.turn_count} turns)\n")
                    for turn in session.turns:
                        t = time.strftime("%H:%M:%S", time.localtime(turn.timestamp))
                        print(f"  {dim(f't{turn.index}')} {dim(t)}  {green(turn.lc)}")
                    print()

            elif cmd == "stats":
                s = session.summary()
                print(f"\n  {bold('Session:')} {s['session_id']}")
                print(f"  Turns:       {s['turns']}")
                print(f"  LC chars:    {s['total_lc_chars']}")
                print(f"  NL chars:    {s['total_nl_chars']}")
                ratio = s['compression_ratio']
                if ratio is not None:
                    print(f"  {bold('Compression:')} {green(f'{ratio*100:.1f}%')}")
                print()

            elif cmd == "bench":
                run_benchmark()

            elif cmd == "dict":
                if not arg:
                    print(red("  Usage: :dict <english_word>"))
                    continue
                token = en_to_lc(arg.lower())
                if token:
                    back = lc_to_en(token)
                    print(f"\n  {bold(arg)} → {green(token)} → {dim(back)}\n")
                else:
                    print(f"  {yellow(f'No LC token found for')}: {arg}\n")

            elif cmd == "ns":
                sub = arg.strip()
                if sub == "list":
                    print(f"\n  {bold('Registered namespaces:')}")
                    for ns, vocab in NAMESPACE_REGISTRY.items():
                        print(f"  {cyan(ns+'.')} — {len(vocab)} terms: "
                              f"{dim(', '.join(list(vocab.keys())[:5]))}{'…' if len(vocab)>5 else ''}")
                    print()
                else:
                    print(red(f"  Unknown ns subcommand: {sub}. Use ':ns list'"))

            else:
                print(red(f"  Unknown command: :{cmd}  (type :help)"))

        else:
            # Default: encode the input
            r = encode(line)
            print_encode_result(r)
            session.add(r.lc, r.original)


def main() -> None:
    run_cli()


if __name__ == "__main__":
    main()
