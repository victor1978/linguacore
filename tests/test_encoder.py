"""Tests for the LinguaCore encoder."""
import pytest
from lingua_core import encode, Intent


class TestIntentDetection:
    def test_query_with_question_mark(self):
        r = encode("What is the current status?")
        assert r.message.intent == Intent.QUERY

    def test_query_with_can_you(self):
        r = encode("Can you analyze this text?")
        assert r.message.intent == Intent.QUERY

    def test_command_imperative(self):
        r = encode("Analyze this text and extract entities.")
        assert r.message.intent == Intent.COMMAND

    def test_command_with_please(self):
        r = encode("Please send a broadcast to all agents.")
        assert r.message.intent == Intent.COMMAND

    def test_cancel_stop(self):
        r = encode("Stop the current stream immediately.")
        assert r.message.intent == Intent.CANCEL

    def test_cancel_interrupt(self):
        r = encode("Interrupt the running process.")
        assert r.message.intent == Intent.CANCEL

    def test_ack_ok(self):
        r = encode("ok")
        assert r.message.intent == Intent.ACK

    def test_ack_acknowledged(self):
        r = encode("Acknowledged.")
        assert r.message.intent == Intent.ACK

    def test_error_report(self):
        r = encode("Error: failed to connect to the database.")
        assert r.message.intent == Intent.ERROR

    def test_watch(self):
        r = encode("Monitor the agent status in real time.")
        assert r.message.intent == Intent.WATCH

    def test_inform(self):
        r = encode("I have completed the analysis.")
        assert r.message.intent == Intent.INFORM

    def test_response(self):
        r = encode("The result is positive with confidence 0.9.")
        assert r.message.intent == Intent.RESPONSE


class TestSubjectExtraction:
    def test_self_from_I(self):
        r = encode("I will analyze the text.")
        assert r.message.subject == "$self"

    def test_all_agents(self):
        r = encode("Notify all agents of the new event.")
        assert r.message.subject == "$all"

    def test_system(self):
        r = encode("The system is processing the request.")
        assert r.message.subject == "$sys"

    def test_default_self(self):
        r = encode("Analyze the data now.")
        assert r.message.subject == "$self"


class TestVerbExtraction:
    def test_analyze_verb(self):
        r = encode("Analyze this document.")
        assert r.message.verb == "anl"

    def test_generate_verb(self):
        r = encode("Generate a summary of the text.")
        assert r.message.verb == "gen"

    def test_send_verb(self):
        r = encode("Send a message to all agents.")
        assert r.message.verb == "snd"

    def test_stop_verb(self):
        r = encode("Stop the stream.")
        assert r.message.verb == "stp"

    def test_search_verb(self):
        r = encode("Search for documents about AI.")
        assert r.message.verb == "srch"

    def test_classify_verb(self):
        r = encode("Classify this image.")
        assert r.message.verb == "cls"

    def test_translate_verb(self):
        r = encode("Translate this text to English.")
        assert r.message.verb == "trn"

    def test_summarize_verb(self):
        r = encode("Summarize the document.")
        assert r.message.verb == "smr"


class TestObjectExtraction:
    def test_text_object(self):
        r = encode("Analyze the text.")
        assert r.message.object_ == "txt"

    def test_image_object(self):
        r = encode("Classify the image.")
        assert r.message.object_ == "img"

    def test_memory_object(self):
        r = encode("Get the memory value.")
        assert r.message.object_ == "mem"


class TestParameterExtraction:
    def test_confidence_param(self):
        r = encode("The analysis result is positive with confidence 0.87.")
        assert "conf" in r.message.params
        assert r.message.params["conf"] == "0.87"

    def test_sentiment_mode(self):
        r = encode("Analyze this text for sentiment.")
        assert "mode" in r.message.params
        assert r.message.params["mode"] == "sent"

    def test_limit_param(self):
        r = encode("List all agents with limit 10.")
        assert "lim" in r.message.params
        assert r.message.params["lim"] == "10"


class TestCompression:
    def test_always_compresses(self):
        sentences = [
            "Analyze this text and tell me the sentiment.",
            "Stop the current stream immediately.",
            "Send a broadcast message to all agents.",
            "What is the status of all connected agents?",
        ]
        for s in sentences:
            r = encode(s)
            assert len(r.lc) < len(r.original), f"LC not shorter for: {s!r}"

    def test_compression_ratio_reasonable(self):
        r = encode("Can you please analyze this text and provide a sentiment analysis with high confidence?")
        assert r.compression_ratio > 0.5, f"Expected >50% compression, got {r.compression_pct}"


class TestItalianInput:
    def test_italian_detected(self):
        r = encode("Analizza questo testo e dimmi il sentimento.")
        assert r.was_translated is True

    def test_italian_verb_extracted(self):
        r = encode("Analizza questo testo.")
        assert r.message.verb == "anl"

    def test_italian_command(self):
        r = encode("Ferma lo stream corrente immediatamente.")
        assert r.message.intent == Intent.CANCEL

    def test_italian_query(self):
        r = encode("Cosa è lo stato di tutti gli agenti?")
        assert r.message.intent == Intent.QUERY

    def test_english_not_translated(self):
        r = encode("Analyze the text for sentiment.")
        assert r.was_translated is False


class TestLCString:
    def test_output_is_string(self):
        r = encode("Analyze the text.")
        assert isinstance(r.lc, str)
        assert len(r.lc) > 0

    def test_intent_prefix_in_output(self):
        r = encode("Analyze the text.")
        assert r.lc.startswith("!")

    def test_frame_separator_in_output(self):
        r = encode("Analyze the text.")
        assert "→" in r.lc

    def test_colon_separator(self):
        r = encode("Analyze the text.")
        assert ":" in r.lc
