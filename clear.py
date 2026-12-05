from server.app.database import db_handler

db = db_handler()
db.setup_database()

db.clear_db()

print("Emptied Database out")