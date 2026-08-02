"""
LinguaCore Session Context Manager
====================================
Tracks conversation history to enable progressive compression.

As a session progresses, subjects and objects that have been
referenced before can be abbreviated further:
  - First mention:    !Q:$self→anl→txt{mode=sent}
  - Second mention:   !Q:$self→anl→@1.obj      (object elided to context ref)
  - With ctx tag:     !R:$self→anl.done→pos{conf=0.87}@s1.2

The context manager also tracks:
  - Active streams (for interrupt resolution)
  - Named agents in the session
  - Running statistics (tokens saved across session)
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .grammar import LCMessage, Intent


# ══════════════════════════════════════════════════════════════════
# TURN — a single message in session history
# ══════════════════════════════════════════════════════════════════

@dataclass
class Turn:
    index: int
    lc: str
    message: LCMessage
    timestamp: float = field(default_factory=time.time)

    @property
    def ref(self) -> str:
        """Context reference string for this turn."""
        return f"t{self.index}"


# ══════════════════════════════════════════════════════════════════
# SESSION CONTEXT
# ══════════════════════════════════════════════════════════════════

class SessionContext:
    """
    Maintains context across a sequence of LC messages in a session.

    Usage
    -----
        ctx = SessionContext("sess1")
        ref = ctx.add("!Q:$self→anl→txt{mode=sent}")
        # ref == "sess1.0"

        # Later, reference previous turn
        ref2 = ctx.add("!R:$self→rsp→@t0")   # refers to turn 0
        print(ctx.resolve("@t0"))              # → the turn 0 message
    """

    def __init__(self, session_id: str = "s0"):
        self.session_id = session_id
        self.turns: List[Turn] = []
        self.agents: Dict[str, Dict[str, Any]] = {}   # agent_id → metadata
        self.active_streams: Dict[str, str] = {}       # stream_id → from_agent
        self.memory: Dict[str, Any] = {}               # shared key-value
        self._total_lc_chars = 0
        self._total_nl_chars = 0

    # ── Turn management ─────────────────────────────────────────

    def add(self, lc_string: str, nl_original: Optional[str] = None) -> str:
        """
        Record a new turn.

        Returns the context reference string (e.g. 'sess1.3').
        """
        msg = LCMessage.from_lc(lc_string)
        turn = Turn(index=len(self.turns), lc=lc_string, message=msg)
        self.turns.append(turn)

        # Update stats
        self._total_lc_chars += len(lc_string)
        if nl_original:
            self._total_nl_chars += len(nl_original)

        return f"{self.session_id}.{turn.index}"

    def get_turn(self, index: int) -> Optional[Turn]:
        if 0 <= index < len(self.turns):
            return self.turns[index]
        return None

    def resolve(self, ref: str) -> Optional[Turn]:
        """Resolve a context reference like '@t3' or '@sess1.3' to a Turn."""
        ref = ref.lstrip("@")
        # Format: tN
        if ref.startswith("t") and ref[1:].isdigit():
            return self.get_turn(int(ref[1:]))
        # Format: session_id.N
        if "." in ref:
            _, idx_str = ref.rsplit(".", 1)
            if idx_str.isdigit():
                return self.get_turn(int(idx_str))
        return None

    # ── Agent tracking ──────────────────────────────────────────

    def register_agent(self, agent_id: str, **metadata: Any) -> None:
        """Register an agent with optional metadata."""
        self.agents[agent_id] = {"id": agent_id, "registered_at": time.time(), **metadata}

    def get_agents(self) -> List[str]:
        return list(self.agents.keys())

    # ── Stream tracking ─────────────────────────────────────────

    def open_stream(self, stream_id: str, from_agent: str) -> None:
        self.active_streams[stream_id] = from_agent

    def close_stream(self, stream_id: str) -> None:
        self.active_streams.pop(stream_id, None)

    def get_active_streams(self) -> Dict[str, str]:
        return dict(self.active_streams)

    # ── Memory ──────────────────────────────────────────────────

    def mem_set(self, key: str, value: Any) -> None:
        self.memory[key] = value

    def mem_get(self, key: str) -> Optional[Any]:
        return self.memory.get(key)

    # ── Statistics ──────────────────────────────────────────────

    @property
    def turn_count(self) -> int:
        return len(self.turns)

    @property
    def session_compression_ratio(self) -> Optional[float]:
        """Overall compression ratio for the session. None if no NL tracked."""
        if self._total_nl_chars == 0:
            return None
        saved = self._total_nl_chars - self._total_lc_chars
        return saved / self._total_nl_chars

    def summary(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "turns": self.turn_count,
            "agents": list(self.agents.keys()),
            "active_streams": len(self.active_streams),
            "total_lc_chars": self._total_lc_chars,
            "total_nl_chars": self._total_nl_chars,
            "compression_ratio": self.session_compression_ratio,
        }

    # ── Recent context helpers ───────────────────────────────────

    def last_subject(self) -> Optional[str]:
        if self.turns:
            return self.turns[-1].message.subject
        return None

    def last_verb(self) -> Optional[str]:
        if self.turns:
            return self.turns[-1].message.verb
        return None

    def last_object(self) -> Optional[str]:
        if self.turns:
            return self.turns[-1].message.object_
        return None

    def get_context_ref(self, turn_index: Optional[int] = None) -> str:
        """Return a context reference string for a given turn (default: latest)."""
        idx = turn_index if turn_index is not None else len(self.turns) - 1
        return f"{self.session_id}.{idx}"

    def __repr__(self) -> str:
        return f"<SessionContext id={self.session_id!r} turns={self.turn_count}>"


# ══════════════════════════════════════════════════════════════════
# SESSION MANAGER — manages multiple sessions
# ══════════════════════════════════════════════════════════════════

class SessionManager:
    """
    Manages multiple active LC sessions.

    Usage
    -----
        mgr = SessionManager()
        sess = mgr.create("sess-001")
        sess.add("!C:$self→anl→txt")
        mgr.get("sess-001")   # retrieve later
    """

    def __init__(self):
        self._sessions: Dict[str, SessionContext] = {}
        self._counter = 0

    def create(self, session_id: Optional[str] = None) -> SessionContext:
        """Create and register a new session."""
        if session_id is None:
            session_id = f"s{self._counter}"
            self._counter += 1
        ctx = SessionContext(session_id)
        self._sessions[session_id] = ctx
        return ctx

    def get(self, session_id: str) -> Optional[SessionContext]:
        return self._sessions.get(session_id)

    def get_or_create(self, session_id: str) -> SessionContext:
        if session_id not in self._sessions:
            return self.create(session_id)
        return self._sessions[session_id]

    def destroy(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)

    def active_sessions(self) -> List[str]:
        return list(self._sessions.keys())

    def global_stats(self) -> Dict[str, Any]:
        total_turns = sum(s.turn_count for s in self._sessions.values())
        return {
            "active_sessions": len(self._sessions),
            "total_turns": total_turns,
        }
