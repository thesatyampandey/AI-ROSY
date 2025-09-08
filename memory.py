import sqlite3
from pathlib import Path
from datetime import datetime
from rich.console import Console
from rich.text import Text

console = Console()

class MemoryManager:
    def __init__(self, db_name: str = "rosy_memory.db"):
        self.db_path = Path(__file__).parent / db_name
        self._initialize_db()

    def _initialize_db(self):
        """Initializes the SQLite database and creates tables if they don't exist."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    content TEXT NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    intent TEXT NOT NULL,
                    argument TEXT,
                    outcome TEXT
                )
            """)
            conn.commit()
        except sqlite3.Error as e:
            console.print(Text(f"Error initializing database: {e}", style="bold red"))
        finally:
            if conn:
                conn.close()

    def save_memory(self, content: str):
        """Saves a piece of textual memory."""
        timestamp = datetime.now().isoformat()
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO memories (timestamp, content) VALUES (?, ?)", (timestamp, content))
            conn.commit()
            console.print(Text(f"Memory saved: '{content[:50]}...'", style="green"))
        except sqlite3.Error as e:
            console.print(Text(f"Error saving memory: {e}", style="bold red"))
        finally:
            if conn:
                conn.close()

    def log_task(self, intent: str, argument: str | None, outcome: str):
        """Logs a performed task with its intent, argument, and outcome."""
        timestamp = datetime.now().isoformat()
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO tasks (timestamp, intent, argument, outcome) VALUES (?, ?, ?, ?)",
                           (timestamp, intent, argument, outcome))
            conn.commit()
            console.print(Text(f"Task logged: Intent='{intent}', Outcome='{outcome}'", style="dim green"))
        except sqlite3.Error as e:
            console.print(Text(f"Error logging task: {e}", style="bold red"))
        finally:
            if conn:
                conn.close()

    def get_memories(self, limit: int = 10) -> list[tuple]:
        """Retrieves the most recent memories."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT timestamp, content FROM memories ORDER BY timestamp DESC LIMIT ?", (limit,))
            return cursor.fetchall()
        except sqlite3.Error as e:
            console.print(Text(f"Error retrieving memories: {e}", style="bold red"))
            return []
        finally:
            if conn:
                conn.close()

    def get_tasks(self, limit: int = 10) -> list[tuple]:
        """Retrieves the most recent logged tasks."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT timestamp, intent, argument, outcome FROM tasks ORDER BY timestamp DESC LIMIT ?", (limit,))
            return cursor.fetchall()
        except sqlite3.Error as e:
            console.print(Text(f"Error retrieving tasks: {e}", style="bold red"))
            return []
        finally:
            if conn:
                conn.close()


