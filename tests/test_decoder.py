"""Tests for the LinguaCore decoder."""
import pytest
from lingua_core import decode, parse, Intent, LCMessage


class TestDecodeBasic:
    def test_decode_query(self):
        r = decode("!Q:$self→anl→txt")
        assert r.english
        assert "analyze" in r.english.lower() or "text" in r.english.lower()

    def test_decode_command(self):
        r = decode("!C:$self→gen→smry")
        assert r.english
        assert "generate" in r.english.lower() or "summary" in r.english.lower()

    def test_decode_inform(self):
        r = decode("!I:$self→anl→res")
        assert r.english

    def test_decode_response(self):
        r = decode("!R:$self→anl→pos{conf=0.87}")
        assert "0.87" in r.english
        assert "confidence" in r.english.lower()

    def test_decode_error(self):
        r = decode("!E:$self→conn→db")
        assert "error" in r.english.lower() or "fail" in r.english.lower()

    def test_decode_ack(self):
        r = decode("!K:$self→ack")
        assert "acknowledge" in r.english.lower() or "confirm" in r.english.lower()

    def test_decode_watch(self):
        r = decode("!W:$self→sub→stat")
        assert "monitor" in r.english.lower() or "watch" in r.english.lower()

    def test_decode_cancel(self):
        r = decode("!X:$self→stp→strm")
        assert "cancel" in r.english.lower() or "stop" in r.english.lower()


class TestSubjectResolution:
    def test_self_to_I(self):
        r = decode("!C:$self→anl→txt")
        # self resolves to "I" in sentence
        assert "please" in r.english.lower() or "analyze" in r.english.lower()

    def test_all_agents(self):
        r = decode("!C:$all→stp")
        assert "all agents" in r.english.lower()

    def test_sys(self):
        r = decode("!I:$sys→run→strm")
        assert "system" in r.english.lower()

    def test_custom_agent(self):
        r = decode("!C:$alice→anl→txt")
        assert "alice" in r.english.lower()


class TestParamRendering:
    def test_conf_param(self):
        r = decode("!R:$self→anl→pos{conf=0.87}")
        assert "0.87" in r.english

    def test_mode_param(self):
        r = decode("!C:$self→anl→txt{mode=sent}")
        assert "sent" in r.english.lower() or "mode" in r.english.lower()

    def test_limit_param(self):
        r = decode("!Q:$self→lst→agt{lim=10}")
        assert "10" in r.english

    def test_multiple_params(self):
        r = decode("!R:$self→cls→pos{conf=0.9,score=0.95}")
        assert "0.9" in r.english or "0.95" in r.english


class TestContextRef:
    def test_context_ref_appended(self):
        r = decode("!Q:$self→anl→txt@sess1.3")
        assert "sess1.3" in r.english


class TestParseErrors:
    def test_missing_colon(self):
        r = decode("Q$self→anl→txt")
        assert "error" in r.english.lower() or "parse" in r.english.lower()

    def test_unknown_intent(self):
        r = decode("!Z:$self→anl→txt")
        assert "error" in r.english.lower() or "parse" in r.english.lower()

    def test_missing_verb(self):
        # Only subject, no verb
        r = decode("!Q:$self")
        assert "error" in r.english.lower() or "parse" in r.english.lower()


class TestDecodeResult:
    def test_returns_string(self):
        r = decode("!C:$self→anl→txt")
        assert isinstance(r.english, str)
        assert len(r.english) > 0

    def test_lc_preserved(self):
        lc = "!C:$self→anl→txt"
        r = decode(lc)
        assert r.lc == lc

    def test_message_parsed(self):
        r = decode("!C:$self→anl→txt{mode=sent}")
        assert r.message is not None
        assert r.message.intent == Intent.COMMAND
        assert r.message.verb == "anl"
        assert r.message.object_ == "txt"
        assert r.message.params.get("mode") == "sent"
