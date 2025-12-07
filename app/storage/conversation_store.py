import sqlite3
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

DB_PATH = Path("data/conversations.db")

class ConversationStore:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _conn(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._conn() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS conversation_turns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    request_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    router_result TEXT,
                    plan TEXT,
                    tool_results TEXT,
                    flags TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()

    def add_turn(
        self,
        session_id: str,
        request_id: str,
        role: str,
        content: str,
        router_result: Optional[Dict[str, Any]] = None,
        plan: Optional[Any] = None,
        tool_results: Optional[Any] = None,
        flags: Optional[Dict[str, Any]] = None,
    ):
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO conversation_turns
                (session_id, request_id, role, content, router_result, plan, tool_results, flags)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    session_id,
                    request_id,
                    role,
                    content,
                    json.dumps(router_result) if router_result else None,
                    json.dumps(plan) if plan else None,
                    json.dumps(tool_results) if tool_results else None,
                    json.dumps(flags) if flags else None,
                ),
            )
            conn.commit()

    def get_history(self, session_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            cur = conn.execute(
                """
                SELECT role, content
                FROM conversation_turns
                WHERE session_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (session_id, limit),
            )
            rows = cur.fetchall()

        history = [{"role": r[0], "content": r[1]} for r in reversed(rows)]
        return history

conversation_store = ConversationStore()
