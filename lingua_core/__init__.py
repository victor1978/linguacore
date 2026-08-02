"""
LinguaCore — Public API
========================
Import the most important symbols from this package.

    from lingua_core import encode, decode, parse, LCMessage, Intent
"""

from .grammar import Intent, LCMessage, parse, build
from .encoder import encode, Encoder, EncodeResult
from .decoder import decode, Decoder, DecodeResult
from .context import SessionContext, SessionManager
from .dictionary import en_to_lc, lc_to_en, register_namespace
from .translator import translate_it_to_en, preprocess

__version__ = "1.0.0"
__author__  = "LinguaCore Project"
__all__ = [
    # grammar
    "Intent", "LCMessage", "parse", "build",
    # encode
    "encode", "Encoder", "EncodeResult",
    # decode
    "decode", "Decoder", "DecodeResult",
    # context
    "SessionContext", "SessionManager",
    # dictionary
    "en_to_lc", "lc_to_en", "register_namespace",
    # translator
    "translate_it_to_en", "preprocess",
]
