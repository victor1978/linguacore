"""
Tests for LinguaCore Compound Frames.
Compound frames allow multiple actions on the same object:
    !C:$self→anl+smr→txt{mode=sent,lim=50}
"""
import pytest
from lingua_core import encode, decode, parse, build, Intent, LCMessage


class TestCompoundEncoding:
    """Encoder correctly detects and encodes compound verb patterns."""

    def test_analyze_and_summarize(self):
        r = encode("Analyze and summarize the text.")
        assert "+" in r.message.verb
        assert "anl" in r.message.verb
        assert "smr" in r.message.verb

    def test_analyze_then_classify(self):
        r = encode("Analyze then classify the document.")
        assert "+" in r.message.verb

    def test_extract_and_translate(self):
        r = encode("Extract and translate the content.")
        assert "+" in r.message.verb

    def test_generate_and_send(self):
        r = encode("Generate and send the report.")
        assert "+" in r.message.verb

    def test_compound_is_still_command(self):
        r = encode("Analyze and summarize the text.")
        assert r.message.intent == Intent.COMMAND

    def test_compound_subject_preserved(self):
        r = encode("Analyze and summarize the text.")
        assert r.message.subject == "$self"

    def test_compound_object_preserved(self):
        r = encode("Analyze and summarize the text.")
        assert r.message.object_ == "txt"

    def test_compound_with_params(self):
        r = encode("Analyze and summarize the text with limit 50.")
        assert "+" in r.message.verb
        assert r.message.params.get("lim") == "50"


class TestCompoundGrammar:
    """LCMessage correctly handles compound verb tokens."""

    def test_is_compound_true(self):
        msg = LCMessage(Intent.COMMAND, "$self", "anl+smr", "txt")
        assert msg.is_compound is True

    def test_is_compound_false(self):
        msg = LCMessage(Intent.COMMAND, "$self", "anl", "txt")
        assert msg.is_compound is False

    def test_verbs_property_compound(self):
        msg = LCMessage(Intent.COMMAND, "$self", "anl+smr", "txt")
        assert msg.verbs == ["anl", "smr"]

    def test_verbs_property_single(self):
        msg = LCMessage(Intent.COMMAND, "$self", "anl", "txt")
        assert msg.verbs == ["anl"]

    def test_three_verb_compound(self):
        msg = LCMessage(Intent.COMMAND, "$self", "anl+smr+cls", "txt")
        assert msg.verbs == ["anl", "smr", "cls"]
        assert msg.is_compound is True

    def test_compound_serialization(self):
        msg = LCMessage(Intent.COMMAND, "$self", "anl+smr", "txt", {"lim": "50"})
        lc = msg.to_lc()
        assert "anl+smr" in lc
        assert lc.startswith("!C:")
        assert "lim=50" in lc

    def test_compound_roundtrip(self):
        original = "!C:$self→anl+smr→txt{lim=50}"
        msg = parse(original)
        assert msg.verb == "anl+smr"
        assert msg.verbs == ["anl", "smr"]
        assert msg.object_ == "txt"
        assert msg.params == {"lim": "50"}
        assert msg.to_lc() == original


class TestCompoundDecoding:
    """Decoder renders compound verbs as 'verb1 and verb2'."""

    def test_decode_two_verbs(self):
        r = decode("!C:$self→anl+smr→txt")
        assert "analyze" in r.english.lower()
        assert "summarize" in r.english.lower()
        assert "and" in r.english.lower()

    def test_decode_three_verbs(self):
        r = decode("!C:$self→anl+smr+cls→txt")
        assert "analyze" in r.english.lower()
        assert "summarize" in r.english.lower()
        assert "classify" in r.english.lower()

    def test_decode_compound_with_params(self):
        r = decode("!C:$self→anl+smr→txt{lim=50,mode=sent}")
        assert "analyze" in r.english.lower()
        assert "summarize" in r.english.lower()
        assert "50" in r.english

    def test_decode_compound_response(self):
        r = decode("!R:$self→anl+cls→pos{conf=0.9}")
        assert r.english  # no crash
        assert "0.9" in r.english


class TestCompoundCompression:
    """Compound frames are more efficient than two separate messages."""

    def test_compound_shorter_than_two_messages(self):
        r1 = encode("Analyze the text for sentiment.")
        r2 = encode("Summarize the text with limit 50 words.")
        combined_single = len(r1.lc) + len(r2.lc)

        compound = "!C:$self→anl+smr→txt{mode=sent,lim=50}"
        assert len(compound) < combined_single

    def test_compound_still_compresses(self):
        r = encode("Analyze and summarize the text with a limit of 50 words.")
        assert r.compression_ratio > 0.3
