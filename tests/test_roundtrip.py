"""
Round-trip and grammar tests for LinguaCore.
Tests that LC strings parse and serialize correctly.
"""
import pytest
from lingua_core import parse, build, encode, decode, Intent, LCMessage


class TestGrammarRoundtrip:
    """LCMessage → serialize → parse → same content."""

    def _roundtrip(self, msg: LCMessage) -> LCMessage:
        lc_str = msg.to_lc()
        return LCMessage.from_lc(lc_str)

    def test_simple_command(self):
        msg = build(Intent.COMMAND, "$self", "anl", "txt")
        rt = self._roundtrip(msg)
        assert rt.intent == Intent.COMMAND
        assert rt.subject == "$self"
        assert rt.verb == "anl"
        assert rt.object_ == "txt"

    def test_with_params(self):
        msg = build(Intent.RESPONSE, "$self", "anl", "pos", conf="0.87")
        rt = self._roundtrip(msg)
        assert rt.params.get("conf") == "0.87"

    def test_with_context_ref(self):
        msg = LCMessage(Intent.QUERY, "$self", "get", "stat", context_ref="sess1.2")
        rt = self._roundtrip(msg)
        assert rt.context_ref == "sess1.2"

    def test_all_subjects(self):
        for subj in ["$self", "$all", "$sys", "$usr", "$alice"]:
            msg = build(Intent.COMMAND, subj, "stp")
            rt = self._roundtrip(msg)
            assert rt.subject == subj

    def test_all_intents(self):
        for intent in Intent:
            msg = build(intent, "$self", "anl")
            lc_str = msg.to_lc()
            assert lc_str.startswith(intent.value)
            rt = LCMessage.from_lc(lc_str)
            assert rt.intent == intent

    def test_multiple_params(self):
        msg = build(Intent.RESPONSE, "$self", "cls", "pos",
                    conf="0.9", score="0.95", lim="10")
        rt = self._roundtrip(msg)
        assert rt.params == {"conf": "0.9", "score": "0.95", "lim": "10"}

    def test_no_object(self):
        msg = build(Intent.ACK, "$self", "ack")
        rt = self._roundtrip(msg)
        assert rt.object_ is None


class TestParseSpecificStrings:
    """Parse known-good LC strings."""

    KNOWN_STRINGS = [
        ("!Q:$self→anl→txt{mode=sent}", Intent.QUERY,    "$self", "anl",  "txt",  {"mode": "sent"}),
        ("!C:$self→gen→smry{lim=100}",  Intent.COMMAND,  "$self", "gen",  "smry", {"lim": "100"}),
        ("!R:$self→anl→pos{conf=0.87}", Intent.RESPONSE, "$self", "anl",  "pos",  {"conf": "0.87"}),
        ("!E:$self→conn→db",            Intent.ERROR,    "$self", "conn", "db",   {}),
        ("!K:$self→ack",                Intent.ACK,      "$self", "ack",  None,   {}),
        ("!X:$self→stp→strm.curr",      Intent.CANCEL,   "$self", "stp",  "strm.curr", {}),
        ("!W:$self→sub→stat",           Intent.WATCH,    "$self", "sub",  "stat", {}),
        ("!I:$all→brd→msg{async=1}",    Intent.INFORM,   "$all",  "brd",  "msg",  {"async": "1"}),
    ]

    @pytest.mark.parametrize("lc,intent,subj,verb,obj,params", KNOWN_STRINGS)
    def test_parse_known(self, lc, intent, subj, verb, obj, params):
        msg = parse(lc)
        assert msg.intent == intent
        assert msg.subject == subj
        assert msg.verb == verb
        assert msg.object_ == obj
        assert msg.params == params


class TestSerializationFormat:
    def test_format_no_params(self):
        msg = build(Intent.COMMAND, "$self", "anl", "txt")
        assert msg.to_lc() == "!C:$self→anl→txt"

    def test_format_with_params(self):
        msg = build(Intent.COMMAND, "$self", "anl", "txt", mode="sent")
        s = msg.to_lc()
        assert s.startswith("!C:$self→anl→txt{")
        assert "mode=sent" in s

    def test_format_no_object(self):
        msg = build(Intent.ACK, "$self", "ack")
        assert msg.to_lc() == "!K:$self→ack"

    def test_format_context_ref(self):
        msg = LCMessage(Intent.QUERY, "$self", "get", context_ref="s0.1")
        s = msg.to_lc()
        assert s.endswith("@s0.1")

    def test_str_alias(self):
        msg = build(Intent.COMMAND, "$self", "anl", "txt")
        assert str(msg) == msg.to_lc()


class TestEncoderDecoderSemanticLoop:
    """Encode NL → LC → decode → should contain key concepts."""

    SEMANTIC_PAIRS = [
        ("Analyze the text for sentiment.",
         ["analyze", "text", "sentiment"]),
        ("Stop the current stream immediately.",
         ["stop", "stream"]),
        ("Error: failed to connect to the database.",
         ["error", "fail"]),
        ("The result is positive with confidence 0.87.",
         ["0.87", "confidence"]),
        ("Monitor all agent status changes.",
         ["monitor", "agent", "status"]),
    ]

    @pytest.mark.parametrize("nl,keywords", SEMANTIC_PAIRS)
    def test_key_concepts_preserved(self, nl, keywords):
        encoded = encode(nl)
        decoded = decode(encoded.lc)
        english_lower = decoded.english.lower()
        matched = [kw for kw in keywords if kw in english_lower]
        assert len(matched) >= 1, (
            f"None of {keywords} found in decoded output: {decoded.english!r}\n"
            f"  (LC was: {encoded.lc!r})"
        )


class TestCompressionGuarantees:
    """Verify compression is always achieved."""

    def test_50_sentence_benchmark(self):
        from lingua_core.cli import BENCHMARK_SENTENCES, BENCHMARK_ITALIAN
        all_sentences = BENCHMARK_SENTENCES + BENCHMARK_ITALIAN
        results = [encode(s) for s in all_sentences]
        compressed = [r for r in results if len(r.lc) < len(r.original)]
        ratio = len(compressed) / len(results)
        assert ratio >= 0.90, (
            f"Only {ratio:.0%} of sentences were compressed. "
            f"Expected ≥90%."
        )

    def test_average_compression_above_50pct(self):
        from lingua_core.cli import BENCHMARK_SENTENCES
        results = [encode(s) for s in BENCHMARK_SENTENCES]
        avg_ratio = sum(r.compression_ratio for r in results) / len(results)
        assert avg_ratio >= 0.50, (
            f"Average compression {avg_ratio:.1%} below 50% threshold."
        )


class TestSessionContext:
    def test_add_and_retrieve(self):
        from lingua_core import SessionContext
        ctx = SessionContext("test")
        ref = ctx.add("!C:$self→anl→txt", "Analyze the text.")
        assert ref == "test.0"
        assert ctx.turn_count == 1

    def test_resolve_turn(self):
        from lingua_core import SessionContext
        ctx = SessionContext("test")
        ctx.add("!C:$self→anl→txt")
        turn = ctx.resolve("@t0")
        assert turn is not None
        assert turn.lc == "!C:$self→anl→txt"

    def test_memory(self):
        from lingua_core import SessionContext
        ctx = SessionContext("test")
        ctx.mem_set("status", "running")
        assert ctx.mem_get("status") == "running"

    def test_stats(self):
        from lingua_core import SessionContext
        ctx = SessionContext("test")
        ctx.add("!C:$self→anl→txt", "Analyze the text for sentiment analysis purposes.")
        s = ctx.summary()
        assert s["turns"] == 1
        assert s["total_lc_chars"] > 0
        assert s["compression_ratio"] is not None
