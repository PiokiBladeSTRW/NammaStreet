from server.app.database import db_handler as db

class IssueManager():
    def __init__(self):
        db.setup_database()

    def create_issue(self, title:str, desc:str, category:str, lat:float, lng:float, image_url:str):
        pass

    def fetch_issues(self):
        pass