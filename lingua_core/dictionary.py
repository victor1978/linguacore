"""
LinguaCore Dictionary v1.0
===========================
Bidirectional vocabulary: English terms ↔ LC tokens.
Also includes Italian → English pre-translation word lists.

Structure
---------
VERBS_EN_TO_LC   : dict[frozenset[str], str]  – English verb synonyms → LC verb token
NOUNS_EN_TO_LC   : dict[frozenset[str], str]  – English noun synonyms → LC noun token
MODS_EN_TO_LC    : dict[frozenset[str], str]  – Modifier/adjective synonyms → LC mod token

LC_TO_EN         : dict[str, str]             – LC token → canonical English word
IT_TO_EN         : dict[str, str]             – Italian word → English word (pre-pass)

NAMESPACE_REGISTRY: dict[str, dict]           – domain namespaces (med., fin., etc.)
"""

from __future__ import annotations
from typing import Dict, Optional, Tuple


# ══════════════════════════════════════════════════════════════════
# SECTION 1 — CORE VOCABULARY (English → LC)
# ══════════════════════════════════════════════════════════════════

# Each entry: tuple of English synonyms → LC token
# Lookup is done by checking if any synonym matches

_VERB_ENTRIES: list[Tuple[Tuple[str, ...], str]] = [
    # --- analysis & cognition ---
    (("analyze", "analyse", "examine", "inspect", "review", "study"),              "anl"),
    (("generate", "produce", "create", "compose", "write", "draft"),               "gen"),
    (("summarize", "summarise", "condense", "abstract", "recap"),                  "smr"),
    (("classify", "categorize", "label", "tag", "sort", "group"),                  "cls"),
    (("predict", "forecast", "estimate", "infer", "anticipate"),                   "prd"),
    (("extract", "pull", "parse", "scrape", "harvest"),                            "ext"),
    (("evaluate", "assess", "score", "rate", "judge", "benchmark"),                "evt"),
    (("compare", "diff", "contrast", "match"),                                     "cmp"),
    (("search", "find", "lookup", "query", "seek", "retrieve"),                    "srch"),
    (("filter", "exclude", "narrow", "prune"),                                     "flt"),
    (("transform", "convert", "map", "reformat", "reshape"),                       "trf"),
    (("translate", "localize"),                                                    "trn"),
    (("embed", "vectorize", "encode_vec"),                                         "emb"),
    (("index", "register", "catalog"),                                             "idx"),
    (("calculate", "compute", "solve", "process"),                                 "calc"),

    # --- data / memory ---
    (("get", "fetch", "read", "load", "retrieve", "obtain"),                       "get"),
    (("set", "write", "store", "save", "persist", "put"),                          "set"),
    (("delete", "remove", "erase", "drop", "clear", "purge"),                      "del"),
    (("update", "modify", "edit", "patch", "change"),                              "upd"),
    (("list", "enumerate", "show", "display", "dump"),                             "lst"),
    (("count", "tally", "measure"),                                                "cnt"),
    (("cache", "buffer", "prefetch"),                                              "cch"),
    (("flush", "reset", "clear_cache"),                                            "fsh"),

    # --- communication ---
    (("send", "dispatch", "push", "emit", "post"),                                 "snd"),
    (("receive", "accept", "consume", "ingest"),                                   "rcv"),
    (("broadcast", "multicast", "announce", "notify_all"),                         "brd"),
    (("notify", "alert", "ping", "wake"),                                          "ntf"),
    (("subscribe", "watch", "listen", "observe", "monitor"),                       "sub"),
    (("publish", "release", "expose"),                                             "pub"),
    (("request", "ask", "inquire"),                                                "req"),
    (("respond", "reply", "answer"),                                               "rsp"),
    (("acknowledge", "confirm", "accept", "ack"),                                  "ack"),

    # --- streaming ---
    (("stream", "pipe", "channel"),                                                "strm"),
    (("interrupt", "interject", "cut"),                                            "intr"),
    (("resume", "continue", "unpause"),                                            "rsm"),
    (("pause", "suspend", "hold"),                                                 "pse"),

    # --- lifecycle ---
    (("start", "begin", "launch", "initiate", "initialize", "boot", "run"),        "sta"),
    (("stop", "halt", "terminate", "kill", "abort", "end", "finish"),              "stp"),
    (("restart", "reboot", "reload"),                                              "rst"),
    (("connect", "join", "attach", "link"),                                        "conn"),
    (("disconnect", "leave", "detach", "unlink"),                                  "dconn"),
    (("spawn", "fork", "create_agent"),                                            "spwn"),
    (("wait", "sleep", "delay", "idle"),                                           "wait"),
    (("retry", "repeat", "redo"),                                                  "rty"),
    (("timeout", "expire"),                                                        "tmo"),

    # --- system ---
    (("log", "record", "trace", "audit"),                                          "log"),
    (("check", "verify", "validate", "test", "ping"),                              "chk"),
    (("authenticate", "authorize", "login"),                                       "auth"),
    (("encrypt", "encode"),                                                        "enc"),
    (("decrypt", "decode"),                                                        "dcd"),
    (("compress", "zip"),                                                          "cpr"),
    (("decompress", "unzip"),                                                      "dcpr"),
    (("synchronize", "sync"),                                                      "syn"),
    (("format", "render", "format_output"),                                        "fmt"),
]

_NOUN_ENTRIES: list[Tuple[Tuple[str, ...], str]] = [
    # --- content ---
    (("text", "string", "sentence", "paragraph", "content"),                      "txt"),
    (("image", "picture", "photo", "screenshot"),                                  "img"),
    (("audio", "sound", "voice", "speech"),                                        "aud"),
    (("video", "clip", "recording"),                                               "vid"),
    (("document", "doc", "file", "pdf"),                                           "doc"),
    (("url", "link", "uri", "endpoint"),                                           "url"),
    (("message", "msg", "packet", "payload"),                                      "msg"),
    (("data", "dataset", "record", "entry"),                                       "dat"),
    (("result", "output", "response_data", "answer"),                              "res"),
    (("input", "request_data", "query_data"),                                      "inp"),

    # --- system objects ---
    (("memory", "mem", "store", "storage"),                                        "mem"),
    (("cache", "buffer"),                                                          "cch"),
    (("queue", "backlog"),                                                         "que"),
    (("stream", "channel", "pipe"),                                                "strm"),
    (("session", "connection", "link"),                                            "sess"),
    (("context", "state", "environment"),                                          "ctx"),
    (("config", "configuration", "settings", "options"),                           "cfg"),
    (("log", "logs", "trace", "audit_log"),                                        "log"),
    (("error", "exception", "fault", "failure"),                                   "err"),
    (("warning", "alert", "notice"),                                               "wrn"),

    # --- agents & system actors ---
    (("agent", "bot", "worker", "process"),                                        "agt"),
    (("user", "human", "operator"),                                                "usr"),
    (("system", "kernel", "platform", "infrastructure"),                           "sys"),
    (("server", "host", "backend"),                                                "srv"),
    (("client", "frontend", "consumer"),                                           "cli"),
    (("api", "interface", "endpoint"),                                             "api"),
    (("network", "net", "topology"),                                               "net"),
    (("database", "db", "datastore"),                                              "db"),

    # --- programming constructs ---
    (("function", "method", "procedure", "routine", "handler"),                    "fn"),
    (("class", "type", "schema", "model"),                                         "cls"),
    (("module", "package", "library", "plugin"),                                   "mod"),
    (("task", "job", "operation", "action"),                                       "tsk"),
    (("event", "signal", "trigger"),                                               "evt"),
    (("callback", "hook", "listener"),                                             "cb"),
    (("template", "pattern", "blueprint"),                                         "tmpl"),

    # --- data types ---
    (("key", "identifier", "id", "name"),                                          "key"),
    (("value", "val", "datum"),                                                    "val"),
    (("timestamp", "time", "date", "datetime"),                                    "ts"),
    (("score", "rating", "rank"),                                                  "score"),
    (("confidence", "certainty", "probability"),                                   "conf"),
    (("status", "state", "condition"),                                             "stat"),
    (("mode", "approach", "method"),                                               "mode"),
    (("format", "encoding", "serialization"),                                      "fmt"),
    (("version", "revision", "release"),                                           "ver"),
    (("tag", "label", "category", "class_label"),                                  "tag"),
    (("limit", "max", "cap", "threshold"),                                         "lim"),
    (("index", "offset", "position"),                                              "idx"),
    (("count", "number", "quantity"),                                              "cnt"),
    (("size", "length", "dimension"),                                              "sz"),

    # --- concepts ---
    (("sentiment", "feeling", "tone", "polarity"),                                 "sent"),
    (("intent", "intention", "purpose", "goal"),                                   "intnt"),
    (("topic", "subject", "theme"),                                                "topic"),
    (("summary", "abstract", "overview"),                                          "smry"),
    (("report", "analysis", "finding"),                                            "rpt"),
    (("rule", "policy", "constraint", "requirement"),                              "rule"),
    (("permission", "access", "authorization"),                                    "perm"),
    (("token", "word", "subword"),                                                 "tok"),
    (("embedding", "vector", "representation"),                                    "embd"),
    (("batch", "chunk", "group"),                                                  "batch"),
]

_MOD_ENTRIES: list[Tuple[Tuple[str, ...], str]] = [
    # --- completion states ---
    (("done", "completed", "finished", "complete", "successful"),                  "done"),
    (("failed", "error", "errored", "broken"),                                     "fail"),
    (("pending", "queued", "waiting", "scheduled"),                               "pend"),
    (("running", "active", "processing", "in_progress"),                           "run"),
    (("idle", "inactive", "sleeping"),                                             "idle"),
    (("ready", "available", "prepared"),                                           "rdy"),
    (("busy", "occupied", "unavailable"),                                          "busy"),

    # --- quality ---
    (("positive", "good", "yes"),                                                  "pos"),
    (("negative", "bad", "no"),                                                    "neg"),
    (("neutral", "mixed", "ambiguous"),                                            "neu"),
    (("high", "large", "big", "great"),                                            "hi"),
    (("low", "small", "little"),                                                   "lo"),
    (("medium", "moderate", "average", "mid"),                                     "med"),
    (("fast", "quick", "rapid"),                                                   "fast"),
    (("slow", "gradual"),                                                          "slow"),

    # --- position / time ---
    (("current", "now", "present"),                                                "curr"),
    (("previous", "last", "prior", "former"),                                      "prev"),
    (("next", "upcoming", "following"),                                            "nxt"),
    (("first", "initial", "earliest"),                                             "fst"),
    (("final", "last", "ultimate"),                                                "lst"),
    (("all", "every", "entire"),                                                   "all"),
    (("any", "some", "certain"),                                                   "any"),
    (("none", "nothing", "empty", "null", "zero"),                                "none"),
    (("new", "fresh", "novel"),                                                    "new"),

    # --- access ---
    (("public", "open", "shared", "global"),                                       "pub"),
    (("private", "restricted", "internal"),                                        "prv"),
    (("local", "on-device", "offline"),                                            "loc"),
    (("remote", "cloud", "distributed"),                                           "rem"),
    (("synchronous", "sync", "blocking"),                                          "sync"),
    (("asynchronous", "async", "non-blocking"),                                    "async"),
    (("live", "real-time", "streaming"),                                           "live"),
    (("raw", "unprocessed", "plain"),                                              "raw"),
    (("processed", "transformed", "clean"),                                        "proc"),
]


# ══════════════════════════════════════════════════════════════════
# SECTION 2 — BUILD LOOKUP INDEXES
# ══════════════════════════════════════════════════════════════════

# Forward: English keyword → LC token
_EN_TO_LC: Dict[str, str] = {}

# Reverse: LC token → canonical English word (first synonym)
LC_TO_EN: Dict[str, str] = {}

def _build_indexes() -> None:
    for entries in (_VERB_ENTRIES, _NOUN_ENTRIES, _MOD_ENTRIES):
        for synonyms, token in entries:
            LC_TO_EN.setdefault(token, synonyms[0])
            for syn in synonyms:
                _EN_TO_LC[syn.lower()] = token

_build_indexes()


def en_to_lc(word: str) -> Optional[str]:
    """Return LC token for an English word, or None if unknown."""
    return _EN_TO_LC.get(word.lower())


def lc_to_en(token: str) -> str:
    """Return canonical English word for an LC token, or the token itself."""
    # Support dotted compound tokens like 'anl.done' → 'analyze (done)'
    if "." in token:
        parts = token.split(".", 1)
        base = lc_to_en(parts[0])
        modifier = lc_to_en(parts[1])
        return f"{base} ({modifier})"
    return LC_TO_EN.get(token, token)


# ══════════════════════════════════════════════════════════════════
# SECTION 3 — ITALIAN → ENGLISH PRE-TRANSLATION
# ══════════════════════════════════════════════════════════════════

IT_TO_EN: Dict[str, str] = {
    # Verbs
    "analizza": "analyze",
    "analizzare": "analyze",
    "analisi": "analyze",
    "genera": "generate",
    "generare": "generate",
    "generazione": "generation",
    "invia": "send",
    "inviare": "send",
    "ricevi": "receive",
    "ricevere": "receive",
    "ferma": "stop",
    "fermare": "stop",
    "interrompi": "interrupt",
    "interrompere": "interrupt",
    "avvia": "start",
    "avviare": "start",
    "inizia": "start",
    "iniziare": "start",
    "termina": "terminate",
    "terminare": "terminate",
    "connetti": "connect",
    "connettere": "connect",
    "disconnetti": "disconnect",
    "disconnettersi": "disconnect",
    "scrivi": "write",
    "scrivere": "write",
    "leggi": "read",
    "leggere": "read",
    "salva": "save",
    "salvare": "save",
    "elimina": "delete",
    "eliminare": "delete",
    "aggiorna": "update",
    "aggiornare": "update",
    "cerca": "search",
    "cercare": "search",
    "trova": "find",
    "trovare": "find",
    "ottieni": "get",
    "ottenere": "get",
    "imposta": "set",
    "impostare": "set",
    "mostra": "show",
    "mostrare": "show",
    "visualizza": "display",
    "visualizzare": "display",
    "carica": "load",
    "caricare": "load",
    "esegui": "run",
    "eseguire": "run",
    "controlla": "check",
    "controllare": "check",
    "verifica": "verify",
    "verificare": "verify",
    "monitora": "monitor",
    "monitorare": "monitor",
    "crea": "create",
    "creare": "create",
    "costruisci": "build",
    "costruire": "build",
    "riassumi": "summarize",
    "riassumere": "summarize",
    "classifica": "classify",
    "classificare": "classify",
    "traduci": "translate",
    "tradurre": "translate",
    "valuta": "evaluate",
    "valutare": "evaluate",
    "calcola": "calculate",
    "calcolare": "calculate",
    "confronta": "compare",
    "confrontare": "compare",
    "filtra": "filter",
    "filtrare": "filter",
    "trasforma": "transform",
    "trasformare": "transform",
    "notifica": "notify",
    "notificare": "notify",
    "pubblica": "publish",
    "pubblicare": "publish",
    "registra": "register",
    "registrare": "register",
    "autentica": "authenticate",
    "autenticare": "authenticate",
    "riprendi": "resume",
    "riprendere": "resume",
    "sospendi": "pause",
    "sospendere": "pause",
    "aspetta": "wait",
    "aspettare": "wait",
    "riprova": "retry",
    "riprovare": "retry",
    "resetta": "reset",
    "resettare": "reset",
    "sincronizza": "synchronize",
    "sincronizzare": "synchronize",
    "comprimi": "compress",
    "comprimere": "compress",
    "formatta": "format",
    "formattare": "format",
    "estrai": "extract",
    "estrarre": "extract",
    "predici": "predict",
    "predire": "predict",
    "prevedi": "predict",
    "prevedere": "predict",
    "incorpora": "embed",
    "incorporare": "embed",
    "indicizza": "index",
    "indicizzare": "index",

    # Nouns
    "testo": "text",
    "immagine": "image",
    "audio": "audio",
    "video": "video",
    "documento": "document",
    "file": "file",
    "messaggio": "message",
    "messaggi": "messages",
    "dati": "data",
    "dato": "data",
    "risultato": "result",
    "risultati": "results",
    "input": "input",
    "output": "output",
    "memoria": "memory",
    "cache": "cache",
    "coda": "queue",
    "stream": "stream",
    "sessione": "session",
    "contesto": "context",
    "configurazione": "configuration",
    "log": "log",
    "errore": "error",
    "errori": "errors",
    "avviso": "warning",
    "avvertimento": "warning",
    "agente": "agent",
    "agenti": "agents",
    "utente": "user",
    "utenti": "users",
    "sistema": "system",
    "server": "server",
    "client": "client",
    "rete": "network",
    "database": "database",
    "db": "database",
    "api": "api",
    "funzione": "function",
    "classe": "class",
    "modulo": "module",
    "libreria": "library",
    "compito": "task",
    "lavoro": "task",
    "evento": "event",
    "segnale": "signal",
    "token": "token",
    "parola": "word",
    "frase": "sentence",
    "chiave": "key",
    "valore": "value",
    "timestamp": "timestamp",
    "ora": "time",
    "tempo": "time",
    "punteggio": "score",
    "confidenza": "confidence",
    "probabilità": "probability",
    "stato": "status",
    "modalità": "mode",
    "formato": "format",
    "versione": "version",
    "etichetta": "label",
    "categoria": "category",
    "limite": "limit",
    "indice": "index",
    "conteggio": "count",
    "dimensione": "size",
    "sentiment": "sentiment",
    "sentimento": "sentiment",
    "intenzione": "intent",
    "obiettivo": "goal",
    "argomento": "topic",
    "sommario": "summary",
    "rapporto": "report",
    "analisi": "analysis",
    "regola": "rule",
    "permesso": "permission",
    "accesso": "access",
    "vettore": "vector",
    "incorporazione": "embedding",
    "batch": "batch",

    # Modifiers
    "completato": "done",
    "completo": "done",
    "finito": "done",
    "fallito": "failed",
    "in_attesa": "pending",
    "attivo": "running",
    "in_esecuzione": "running",
    "inattivo": "idle",
    "pronto": "ready",
    "disponibile": "ready",
    "occupato": "busy",
    "positivo": "positive",
    "negativo": "negative",
    "neutro": "neutral",
    "alto": "high",
    "basso": "low",
    "medio": "medium",
    "veloce": "fast",
    "rapido": "fast",
    "lento": "slow",
    "corrente": "current",
    "attuale": "current",
    "precedente": "previous",
    "prossimo": "next",
    "primo": "first",
    "ultimo": "last",
    "tutto": "all",
    "tutti": "all",
    "tutte": "all",
    "qualsiasi": "any",
    "nessuno": "none",
    "nessuna": "none",
    "nuovo": "new",
    "nuova": "new",
    "pubblico": "public",
    "privato": "private",
    "locale": "local",
    "remoto": "remote",
    "sincrono": "synchronous",
    "asincrono": "asynchronous",
    "live": "live",
    "grezzo": "raw",
    "processato": "processed",

    # Question / intent words
    "cosa": "what",
    "che": "what",
    "chi": "who",
    "quando": "when",
    "dove": "where",
    "perché": "why",
    "come": "how",
    "quale": "which",
    "quali": "which",
    "quanti": "how many",
    "quante": "how many",
    "puoi": "can you",
    "potresti": "could you",
    "riesci": "can you",
    "dammi": "give me",
    "dimmi": "tell me",
    "mostrami": "show me",
    "fammi": "make me",

    # Filler / function words (map to empty or English equiv)
    "il": "",
    "lo": "",
    "la": "",
    "le": "",
    "i": "",
    "gli": "",
    "un": "a",
    "uno": "a",
    "una": "a",
    "del": "of",
    "della": "of",
    "dello": "of",
    "dei": "of",
    "degli": "of",
    "delle": "of",
    "al": "to",
    "alla": "to",
    "allo": "to",
    "ai": "to",
    "agli": "to",
    "alle": "to",
    "nel": "in",
    "nella": "in",
    "nello": "in",
    "nei": "in",
    "negli": "in",
    "nelle": "in",
    "di": "of",
    "da": "from",
    "in": "in",
    "con": "with",
    "su": "on",
    "per": "for",
    "tra": "between",
    "fra": "between",
    "e": "and",
    "o": "or",
    "ma": "but",
    "non": "not",
    "ho": "I have",
    "hai": "you have",
    "ha": "has",
    "sono": "I am",
    "sei": "you are",
    "è": "is",
    "siamo": "we are",
    "siete": "you are",
    "sono_pl": "they are",
    "questo": "this",
    "questa": "this",
    "questi": "these",
    "queste": "these",
    "quello": "that",
    "quella": "that",
    "ciao": "hello",
    "grazie": "thanks",
    "prego": "please",
    "per_favore": "please",
    "immediatamente": "immediately",
    "subito": "immediately",
    "ora": "now",
    "adesso": "now",
    "già": "already",
    "ancora": "still",
    "sempre": "always",
    "mai": "never",
}


# ══════════════════════════════════════════════════════════════════
# SECTION 4 — NAMESPACE REGISTRY (extensible vocabulary)
# ══════════════════════════════════════════════════════════════════

NAMESPACE_REGISTRY: Dict[str, Dict[str, str]] = {
    # Medical domain
    "med": {
        "diagnosis": "med.diag",
        "patient":   "med.pt",
        "symptom":   "med.sym",
        "treatment": "med.trt",
        "dosage":    "med.dos",
        "drug":      "med.drug",
        "vitals":    "med.vit",
        "lab":       "med.lab",
    },
    # Financial domain
    "fin": {
        "transaction": "fin.txn",
        "balance":     "fin.bal",
        "portfolio":   "fin.pfl",
        "asset":       "fin.ast",
        "price":       "fin.prc",
        "market":      "fin.mkt",
        "trade":       "fin.trd",
        "risk":        "fin.rsk",
    },
    # Legal domain
    "leg": {
        "contract":   "leg.ctr",
        "clause":     "leg.cls",
        "party":      "leg.pty",
        "jurisdiction":"leg.jur",
        "obligation": "leg.obl",
        "right":      "leg.rgt",
    },
    # DevOps domain
    "ops": {
        "deployment": "ops.dpl",
        "container":  "ops.ctr",
        "pod":        "ops.pod",
        "cluster":    "ops.clr",
        "pipeline":   "ops.pip",
        "artifact":   "ops.art",
        "rollback":   "ops.rlb",
        "health":     "ops.hlt",
    },
}


def register_namespace(ns: str, vocab: Dict[str, str]) -> None:
    """Register a custom namespace vocabulary at runtime."""
    NAMESPACE_REGISTRY[ns] = vocab


def resolve_namespace_token(word: str) -> Optional[str]:
    """Check if a word matches any namespace vocabulary entry."""
    word_lower = word.lower()
    for ns, vocab in NAMESPACE_REGISTRY.items():
        if word_lower in vocab:
            return vocab[word_lower]
    return None


def get_full_vocabulary() -> Dict[str, str]:
    """Return the complete EN→LC dictionary including all namespaces."""
    full: Dict[str, str] = dict(_EN_TO_LC)
    for ns, vocab in NAMESPACE_REGISTRY.items():
        for word, token in vocab.items():
            full[word] = token
    return full
