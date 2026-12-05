from server.app.database import db_handler as db
import server.app.logic as logic

import uuid
from PIL import Image
from pathlib import Path

imgVerify = logic.ImageVerifier()
wardHandler = logic.WardHandler()

class IssueManager():
    def __init__(self):
        db.setup_database()

        self.BASE_DIR = Path(__file__).parent.parent.parent
        self.UPLOAD_DIR = self.BASE_DIR / "uploads"

        self.category_to_dept ={
            "Roads": "Roads"
        }

    def create_issue(self, title:str, desc:str, category:str, lat:float, lng:float, image_file):

        file_name = self.image_handle(image_file, lat, lng)

        ward = wardHandler.obtain_ward(lat, lng)
        corp = wardHandler.obtain_corp(ward)
        dept = self.category_to_dept.get(category, "Other")
        image_url = f"/uploads/{file_name}"

        db.add_issue(title, category, lat, lng, ward, corp, image_url, desc, dept)       
        

    def fetch_issues(self, ward, category, status, corp, sort):

        result = db.get_issues(ward, category, status, corp, sort)

        return result
        

    def image_handle(self, image_file, lat:float, lng:float):
        # Image Verification and Storage
        if( not imgVerify.is_valid_image(image_file, lat, lng)):
            raise BaseException
    
        file_name = f"{uuid.uuid4().hex}.jpg"
        file_dest = self.UPLOAD_DIR / file_name

        image_file.seek(0)
        with Image.open(image_file) as img:
            img.convert("RGB").save(file_dest, format = "JPEG", quality=85)

        return file_name