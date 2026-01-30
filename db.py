import sqlite3


class ScoreDB:
    def __init__(self, db_path="scores.db"):
        self.db_path = db_path
        self._init_db()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        conn = self._connect()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT NOT NULL,
            score INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        conn.commit()
        conn.close()

    def save_score(self, name, score):
        conn = self._connect()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO scores(player_name, score) VALUES (?, ?)",
            (name, score)
        )
        conn.commit()
        conn.close()

    def fetch_highscores(self, limit=10):
        conn = self._connect()
        cur = conn.cursor()
        cur.execute(
            "SELECT player_name, score FROM scores ORDER BY score DESC LIMIT ?",
            (limit,)
        )
        rows = cur.fetchall()
        conn.close()
        return rows
