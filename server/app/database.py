import sqlite3
from pathlib import Path

class db_handler:
    def __init__(self):
        self.BASE_DIR = Path(__file__).parent.parent
        self.DB_DIR = self.BASE_DIR / "database"
        self.DB_NAME = self.DB_DIR / "issues.db"

    # DB : ID {auto increment} | Title | Desc | Category | Lat | Lng | Ward | Corp | Dept | Image URL | Status | Time Raised | Time Pended Resolve | Time Resolved |
    def setup_database(self):
        self.DB_DIR.mkdir(parents=True, exist_ok=True)

        conn = sqlite3.connect(self.DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS issues (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                desc TEXT,
                category TEXT NOT NULL,

                lat REAL NOT NULL,
                lng REAL NOT NULL,
                ward INTEGER NOT NULL,
                corp TEXT NOT NULL,
                dept TEXT,

                image_url TEXT NOT NULL,
                status TEXT NOT NULL,

                time_raised INT NOT NULL,
                time_pended_resolved INT,
                time_resolved INT
            )
        """)

        conn.commit()
        conn.close()

        print("Table Created Successfully")