import json
import sqlite3
from pathlib import Path
from typing import Dict, Any, List

DB_NAME = "assessments.db"

class Storage:
    def __init__(self, db_path: str | None = None):
        if db_path is None:
            db_path = Path(__file__).resolve().parent.parent / DB_NAME
        self.db_path = Path(db_path)
        self.conn = sqlite3.connect(self.db_path)
        self._ensure_schema()

    def _ensure_schema(self):
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                data TEXT NOT NULL,
                results TEXT NOT NULL,
                fired_rules TEXT NOT NULL
            )
            """
        )
        self.conn.commit()

    def save_assessment(self, timestamp: str, data: Dict[str, Any], results: Dict[str, Any], fired_rules: List[Dict]):
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO assessments (timestamp, data, results, fired_rules) VALUES (?,?,?,?)",
            (
                timestamp,
                json.dumps(data),
                json.dumps(results),
                json.dumps(fired_rules),
            ),
        )
        self.conn.commit()
        return cur.lastrowid

    def list_assessments(self) -> List[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT id, timestamp, data, results FROM assessments ORDER BY id DESC")
        rows = cur.fetchall()
        assessments = []
        for row in rows:
            aid, ts, data_json, results_json = row
            assessments.append({
                "id": aid,
                "timestamp": ts,
                "data": json.loads(data_json),
                "results": json.loads(results_json),
            })
        return assessments
