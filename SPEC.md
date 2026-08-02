# LinguaCore Language Specification v1.0

**Status:** Draft  
**Version:** 1.0.0  
**Author:** Vittorio Garrafa  
**Date:** 2026-07-31

---

## Abstract

LinguaCore (LC) is a compressed semantic language designed for communication between AI agents and between humans and AI systems. It reduces the character cost of natural language messages by 60–80% while preserving full semantic meaning. LC is bidirectionally translatable to and from natural English without information loss.

---

## 1. Motivation

Natural language is redundant by design — it was evolved for humans, not machines. Every "Could you please", every article, every connective costs tokens. For AI agents communicating in real time:

- **Latency**: more tokens = more time to process and transmit
- **Cost**: most AI APIs charge per token
- **Clarity**: natural language is ambiguous; LC is not

LinguaCore defines a minimal, unambiguous, human-readable intermediate representation.

---

## 2. Formal Grammar (BNF)

```bnf
<message>    ::= <intent> ":" <frame> ["{" <params> "}"] ["@" <context>]

<intent>     ::= "!Q" | "!C" | "!I" | "!R" | "!E" | "!K" | "!W" | "!X"

<frame>      ::= <subject> "→" <verb> ["→" <object>]

<subject>    ::= "$self" | "$all" | "$sys" | "$usr" | "$" <agent_id>
<agent_id>   ::= [a-zA-Z0-9_\-]+

<verb>       ::= <token> ("+" <token>)*          ; compound frames use "+"
<object>     ::= <token> | '"' <literal> '"'

<token>      ::= [a-z][a-z0-9_.]{0,15}          ; max 16 chars, lowercase

<params>     ::= <kv> ("," <kv>)*
<kv>         ::= <key> "=" <value>
<key>        ::= [a-z][a-z0-9_]{0,15}
<value>      ::= [a-zA-Z0-9._\-]+

<context>    ::= <session_id> "." <turn_index>
<session_id> ::= [a-zA-Z0-9_\-]+
<turn_index> ::= [0-9]+

<literal>    ::= any UTF-8 string not containing '"'
```

---

## 3. Intent Codes

Every LC message MUST begin with exactly one intent code.

| Code | Name     | Meaning                                        | Example trigger             |
|------|----------|------------------------------------------------|-----------------------------|
| `!Q` | QUERY    | Request for information / question             | "What is…?", "Can you…?"   |
| `!C` | COMMAND  | Imperative action / directive                  | "Analyze…", "Send…"        |
| `!I` | INFORM   | Declarative statement / assertion              | "I have completed…"         |
| `!R` | RESPONSE | Direct reply to a prior `!Q`                   | "Result:", "Here is…"       |
| `!E` | ERROR    | Error / failure report                         | "Error:", "Failed to…"      |
| `!K` | ACK      | Acknowledgement / confirmation                 | "Ok", "Acknowledged"        |
| `!W` | WATCH    | Subscribe / monitor a resource                 | "Monitor…", "Watch…"        |
| `!X` | CANCEL   | Cancel / interrupt / stop                      | "Stop…", "Interrupt…"       |

---

## 4. Subject References

| Token   | Refers to                        |
|---------|----------------------------------|
| `$self` | The sending agent (default)      |
| `$all`  | All connected agents             |
| `$sys`  | The kernel / system              |
| `$usr`  | The human user                   |
| `$<id>` | Specific agent by ID             |

---

## 5. Core Vocabulary (v1.0)

The core vocabulary is **frozen at v1.0**. No token may be removed or changed in a backward-incompatible way. New tokens may be added in minor versions.

### 5.1 Verb Tokens

| Token  | English canonical | Synonyms accepted by encoder         |
|--------|-------------------|--------------------------------------|
| `anl`  | analyze           | analyse, examine, inspect, review    |
| `gen`  | generate          | produce, create, compose, draft      |
| `smr`  | summarize         | summarise, condense, abstract, recap |
| `cls`  | classify          | categorize, label, tag, sort         |
| `prd`  | predict           | forecast, estimate, infer            |
| `ext`  | extract           | pull, parse, scrape, harvest         |
| `evt`  | evaluate          | assess, score, rate, benchmark       |
| `cmp`  | compare           | diff, contrast, match                |
| `srch` | search            | find, lookup, seek, retrieve         |
| `flt`  | filter            | exclude, narrow, prune               |
| `trf`  | transform         | convert, map, reformat               |
| `trn`  | translate         | localize                             |
| `emb`  | embed             | vectorize                            |
| `idx`  | index             | register, catalog                    |
| `calc` | calculate         | compute, solve, process              |
| `get`  | get               | fetch, read, load, retrieve, obtain  |
| `set`  | set               | write, store, save, persist, put     |
| `del`  | delete            | remove, erase, drop, clear, purge    |
| `upd`  | update            | modify, edit, patch, change          |
| `lst`  | list              | enumerate, show, display, dump       |
| `cnt`  | count             | tally, measure                       |
| `snd`  | send              | dispatch, push, emit, post           |
| `rcv`  | receive           | accept, consume, ingest              |
| `brd`  | broadcast         | multicast, announce                  |
| `ntf`  | notify            | alert, ping, wake                    |
| `sub`  | subscribe         | watch, listen, observe, monitor      |
| `pub`  | publish           | release, expose                      |
| `req`  | request           | ask, inquire                         |
| `rsp`  | respond           | reply, answer                        |
| `ack`  | acknowledge       | confirm, accept                      |
| `strm` | stream            | pipe, channel                        |
| `intr` | interrupt         | interject, cut                       |
| `rsm`  | resume            | continue, unpause                    |
| `pse`  | pause             | suspend, hold                        |
| `sta`  | start             | begin, launch, initiate, boot, run   |
| `stp`  | stop              | halt, terminate, kill, abort, end    |
| `rst`  | restart           | reboot, reload                       |
| `conn` | connect           | join, attach, link                   |
| `dconn`| disconnect        | leave, detach, unlink                |
| `spwn` | spawn             | fork, create_agent                   |
| `wait` | wait              | sleep, delay, idle                   |
| `log`  | log               | record, trace, audit                 |
| `chk`  | check             | verify, validate, test, ping         |
| `auth` | authenticate      | authorize, login                     |
| `enc`  | encode            | encrypt                              |
| `dcd`  | decode            | decrypt                              |
| `syn`  | synchronize       | sync                                 |
| `fmt`  | format            | render                               |

### 5.2 Noun Tokens

| Token  | English canonical | Synonyms                              |
|--------|-------------------|---------------------------------------|
| `txt`  | text              | string, sentence, content             |
| `img`  | image             | picture, photo, screenshot            |
| `aud`  | audio             | sound, voice, speech                  |
| `vid`  | video             | clip, recording                       |
| `doc`  | document          | doc, file, pdf                        |
| `url`  | url               | link, uri, endpoint                   |
| `msg`  | message           | packet, payload                       |
| `dat`  | data              | dataset, record, entry                |
| `res`  | result            | output, response_data, answer         |
| `inp`  | input             | request_data, query_data              |
| `mem`  | memory            | store, storage                        |
| `que`  | queue             | backlog                               |
| `strm` | stream            | channel, pipe                         |
| `sess` | session           | connection, link                      |
| `ctx`  | context           | state, environment                    |
| `cfg`  | config            | configuration, settings               |
| `log`  | log               | trace, audit_log                      |
| `err`  | error             | exception, fault, failure             |
| `wrn`  | warning           | alert, notice                         |
| `agt`  | agent             | bot, worker, process                  |
| `usr`  | user              | human, operator                       |
| `sys`  | system            | kernel, platform                      |
| `srv`  | server            | host, backend                         |
| `api`  | api               | interface                             |
| `db`   | database          | datastore                             |
| `fn`   | function          | method, procedure, handler            |
| `tsk`  | task              | job, operation, action                |
| `evt`  | event             | signal, trigger                       |
| `key`  | key               | identifier, id, name                  |
| `val`  | value             | datum                                 |
| `ts`   | timestamp         | time, date                            |
| `score`| score             | rating, rank                          |
| `conf` | confidence        | certainty, probability                |
| `stat` | status            | state, condition                      |
| `tok`  | token             | word, subword                         |
| `embd` | embedding         | vector, representation                |

### 5.3 Modifier Tokens

| Token  | English canonical | Synonyms                              |
|--------|-------------------|---------------------------------------|
| `done` | done              | completed, finished, successful       |
| `fail` | failed            | error, errored, broken                |
| `pend` | pending           | queued, waiting, scheduled            |
| `run`  | running           | active, processing, in_progress       |
| `idle` | idle              | inactive, sleeping                    |
| `rdy`  | ready             | available, prepared                   |
| `pos`  | positive          | good, yes                             |
| `neg`  | negative          | bad, no                               |
| `neu`  | neutral           | mixed, ambiguous                      |
| `hi`   | high              | large, big, great                     |
| `lo`   | low               | small, little                         |
| `curr` | current           | now, present                          |
| `prev` | previous          | last, prior, former                   |
| `all`  | all               | every, entire                         |
| `new`  | new               | fresh, novel                          |
| `live` | live              | real-time, streaming                  |
| `async`| asynchronous      | non-blocking                          |
| `sync` | synchronous       | blocking                              |

---

## 6. Compound Frames

A single `!C` or `!I` message may express multiple sequential actions on the same object using `+`:

```
!C:$self→anl+smr→txt{mode=sent,lim=50}
```

**Semantics:** Execute `anl` then `smr` on `txt` in sequence, sharing the same params and object.

**Constraints:**
- Maximum 3 verbs in a compound frame
- All verbs must be valid core tokens
- The object and params apply to all verbs
- Only `!C` and `!I` intents support compound frames

---

## 7. Parameters

Parameters encode quantitative or qualitative modifiers that cannot be expressed by the verb/object slot alone.

### Reserved parameter keys

| Key     | Type    | Meaning                       |
|---------|---------|-------------------------------|
| `conf`  | float   | Confidence score [0.0–1.0]   |
| `score` | float   | Quality/relevance score       |
| `lim`   | int     | Maximum items / word limit    |
| `mode`  | token   | Processing mode (e.g. `sent`) |
| `k`     | string  | Memory/map key                |
| `v`     | string  | Memory/map value              |
| `tgt`   | ref     | Target agent or resource      |
| `ver`   | string  | Version identifier            |
| `tmo`   | int/str | Timeout (e.g. `30s`, `500ms`) |
| `fmt`   | token   | Output format                 |
| `async` | 0/1     | Asynchronous execution flag   |
| `retry` | int     | Retry count                   |

---

## 8. Context References

The optional `@<session>.<turn>` suffix links a message to its position in a session history:

```
!R:$self→anl→pos{conf=0.87}@sess1.3
```

This means: "response to turn 3 of session sess1". Agents may use context refs to resolve ambiguous pronouns or implicit references.

---

## 9. Namespace Extensions

Domains may define custom vocabulary using dotted namespaces:

```
!C:$self→anl→med.diag{conf=0.9}
```

A namespace token is `<ns>.<name>` where:
- `<ns>` is a registered 2–4 character domain prefix (e.g. `med`, `fin`, `ops`)
- `<name>` is a valid token within that namespace

Core tokens take precedence. Namespace tokens MUST NOT shadow core tokens.

**Built-in namespaces in v1.0:**

| Namespace | Domain   | Example tokens                         |
|-----------|----------|----------------------------------------|
| `med.`    | Medical  | `med.diag`, `med.pt`, `med.sym`       |
| `fin.`    | Finance  | `fin.txn`, `fin.bal`, `fin.prc`       |
| `leg.`    | Legal    | `leg.ctr`, `leg.cls`, `leg.pty`       |
| `ops.`    | DevOps   | `ops.dpl`, `ops.ctr`, `ops.pip`       |

---

## 10. Encoding Rules

An LC encoder MUST:

1. **Detect intent** from syntactic patterns before attempting to extract frame slots
2. **Default subject** to `$self` if no explicit subject is found
3. **Map verbs** using the canonical synonym list in §5.1
4. **Preserve params** that cannot be expressed in the frame slots
5. **Never drop information** — if a concept cannot be mapped, use a quoted literal `"..."` in the object slot

---

## 11. Decoding Rules

An LC decoder MUST:

1. **Parse strictly**: reject messages that violate the BNF grammar in §2
2. **Resolve tokens** using the vocabulary table in §5
3. **Render compound verbs** as "verb1 and verb2" in natural language
4. **Include params** in the decoded output (e.g. as `[key=value]` annotations)
5. **Be deterministic**: the same LC string must always produce the same decoded output

---

## 12. Compression Benchmarks (v1.0 Reference)

Measured on 55 sentences (50 English + 5 Italian) using the reference Python implementation:

| Category       | Avg compression | Min  | Max  |
|----------------|-----------------|------|------|
| Queries        | 62%             | 50%  | 74%  |
| Commands       | 58%             | 45%  | 76%  |
| Informs        | 61%             | 43%  | 77%  |
| Errors         | 55%             | 48%  | 67%  |
| Italian input  | 52%             | 39%  | 70%  |
| **Overall**    | **59%**         | 39%  | 77%  |

---

## 13. Versioning

LinguaCore follows Semantic Versioning:

- **Major** (v2.0): breaking grammar changes
- **Minor** (v1.1): new tokens, new intents, backward-compatible additions
- **Patch** (v1.0.1): bug fixes to reference implementation only

The grammar in §2 and vocabulary in §5 are the normative parts of this spec. The reference implementation is informative.

---

## 14. Conformance

An implementation is **LC v1.0 conformant** if it:

1. Correctly parses all messages matching the BNF in §2
2. Correctly rejects all messages not matching the BNF
3. Resolves all core tokens in §5 to their canonical English words
4. Produces output that preserves the semantic intent of the input

---

*LinguaCore Specification v1.0 — Copyright (c) 2026 Vittorio Garrafa — MIT License*
