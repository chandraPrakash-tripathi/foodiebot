import uuid
from datetime import datetime, timedelta
from collections import defaultdict

# ── In-memory session store (replace with Redis in production) ────────────────
_sessions:    dict[str, dict] = {}
SESSION_TTL   = timedelta(minutes=30)
MAX_HISTORY   = 10   # max message pairs per session

def get_or_create(session_id: str | None) -> tuple[str, dict]:
    """Return (session_id, session_data). Creates new session if needed."""
    now = datetime.utcnow()

    # Create new session if no ID given or session expired
    if not session_id or session_id not in _sessions:
        session_id = str(uuid.uuid4())
        _sessions[session_id] = {
            "history":    [],
            "last_items": [],
            "created_at": now,
            "updated_at": now,
        }
        return session_id, _sessions[session_id]

    session = _sessions[session_id]

    # Expire old sessions
    if now - session["updated_at"] > SESSION_TTL:
        _sessions[session_id] = {
            "history":    [],
            "last_items": [],
            "created_at": now,
            "updated_at": now,
        }

    session["updated_at"] = now
    return session_id, _sessions[session_id]


def update(session_id: str, user_msg: str, assistant_msg: str,
           last_items: list) -> None:
    """Append turn to history and update last retrieved items."""
    if session_id not in _sessions:
        return

    session = _sessions[session_id]
    session["history"].append({"role": "user",      "content": user_msg})
    session["history"].append({"role": "assistant", "content": assistant_msg})
    session["last_items"] = last_items

    # Keep only last MAX_HISTORY messages
    if len(session["history"]) > MAX_HISTORY * 2:
        session["history"] = session["history"][-(MAX_HISTORY * 2):]


def clear(session_id: str) -> bool:
    """Clear a session (e.g. on goodbye intent)."""
    if session_id in _sessions:
        del _sessions[session_id]
        return True
    return False


def stats() -> dict:
    """Active session count — useful for health check."""
    return {"active_sessions": len(_sessions)}