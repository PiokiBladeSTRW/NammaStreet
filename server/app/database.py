import sqlite3
from datetime import datetime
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

                time_raised REAL NOT NULL,
                time_pended_resolved REAL,
                time_resolved REAL
            )
        """)

        conn.commit()
        conn.close()

        print("Table Created Successfully")

    def add_issue(self, title: str, category: str, lat:float, lng:float, ward:int, corp: str, image_url: str, desc: str = "", dept: str =""):
        
        conn = sqlite3.connect(self.DB_NAME)
        cursor = conn.cursor()

        # Default Vals
        time_raised = datetime.now().timestamp()
        status = "Pending"

        cursor.execute("""
            INSERT INTO issues (
                title,
                desc,
                category,
                lat,
                lng,
                ward,
                corp,
                dept,
                image_url,
                status,
                time_raised
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (title, desc, category, lat, lng, ward, corp, dept, image_url, status, time_raised))

        conn.commit()
        conn.close()

    def get_issues(self, ward: int, category: str, status: str, corp: str, sort: str ) -> list[dict]:

        conn = sqlite3.connect(self.DB_NAME)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        query = "SELECT * FROM issues WHERE 1=1"
        params = []

        # Attachment of Filters and Sorting
        filters = {
            "ward": ward,
            "category": category,
            "status": status,
            "corp": corp,
        }

        sort_options = {
            "Newest": "time_raised DESC",
            "Oldest": "time_raised ASC"
        }

        for column, value in filters.items():
            if value is not None:
                query += f" AND {column} = ?"
                params.append(value)

        order_by = sort_options.get(sort, "time_raised DESC")
        query += f" ORDER BY {order_by}"

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()    

        return [dict(row) for row in rows]

    def update_status(self, issue_id: int, status: str) -> bool:
        conn = sqlite3.connect(self.DB_NAME)
        cursor = conn.cursor()

        now = datetime.now().timestamp()

        if(status == "Resolved"):
            cursor.execute("UPDATE issues SET status = ?, time_resolved = ? WHERE id = ?", (status, now, issue_id))
        elif(status == "Pending Resolved"):
            cursor.execute("UPDATE issues SET status = ?, time_pended_resolved = ? WHERE id = ?", (status, now, issue_id))
        else:
            cursor.execute("UPDATE issues SET status = ? WHERE id = ?", (status, issue_id))

        success = cursor.rowcount >0
        conn.commit()
        conn.close()

        return success

    def get_ward_scores(self) -> list[dict]:
        conn = sqlite3.connect(self.DB_NAME)
        conn.row_factory = sqlite3.Row

        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                ward,
                corp,
                COUNT(*) AS total,
                SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END) AS resolved
            FROM issues
            GROUP BY ward
            ORDER BY ward ASC
        """)

        rows = cursor.fetchall()
        conn.close()


        results = []
        for r in rows:
            total = r["total"]
            resolved = r["resolved"] or 0

            if(total > 0):
                score = round((resolved/total) * 100)
            else:
                score = 0

            results.append({
                "ward": r["ward"],
                "corp": r["corp"],
                "total": total,
                "resolved": resolved,
                "score": score,
            })

        return results