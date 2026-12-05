from server.app.database import db_handler
import server.app.logic as logic

import uuid
from PIL import Image
from pathlib import Path


class IssueManager():
    def __init__(self):
        self.db = db_handler()
        self.imgVerify = logic.ImageVerifier()
        self.wardHandler = logic.WardHandler()

        self.db.setup_database()

        self.BASE_DIR = Path(__file__).parent.parent.parent
        self.UPLOAD_DIR = self.BASE_DIR / "uploads"

        self.UPLOAD_DIR.mkdir(parents= True, exist_ok=True)

        self.category_to_dept = {
            "Roads & Footpaths": "GBA City Corp - Roads & Infra",
            "Solid Waste & Sanitation": "GBA City Corp - Solid Waste Mgmt",
            "Water Supply": "BWSSB",
            "Drainage & Sewage": "BWSSB (Sewage) / GBA Corp (Stormwater)",
            "Streetlights & Electrical": "GBA City Corp / BESCOM",
            "Parks, Trees & Public Spaces": "GBA City Corp - Horticulture / Forestry",
            "Public Health & Animals": "GBA City Corp - Health / Animal Husbandry",
            "Buildings & Urban Violations": "GBA City Corp - Town Planning / Revenue",
            "Other / Custom": "GBA City Corp - General Ward Triage",
        }

    def create_issue(self, title:str, desc:str, category:str, lat:float, lng:float, image_file):

        file_name = self.image_handle(image_file, lat, lng)

        wardData= self.wardHandler.obtain_ward(lat, lng)
        ward = wardData["ward_id"]
        corp = wardData["corporation"]

        dept = self.category_to_dept.get(category, "Other")
        image_url = f"/uploads/{file_name}"

        self.db.add_issue(title, category, lat, lng, ward, corp, image_url, desc, dept)       
        

    def fetch_issues(self, ward, category, status, corp, sort):

        result = self.db.get_issues(ward, category, status, corp, sort)

        return result

    def update_status(self, issue_id: int, status: str):
        return self.db.update_status(issue_id, status)

    def get_ward_scores(self):
        return self.db.get_ward_scores() 
        

    def image_handle(self, image_file, lat:float, lng:float):
        # Image Verification and Storage
        if( not self.imgVerify.is_valid_image(image_file, lat, lng)):
            raise ValueError("Image Failed EXIF Verification")
    
        file_name = f"{uuid.uuid4().hex}.jpg"
        file_dest = self.UPLOAD_DIR / file_name

        image_file.seek(0)
        with Image.open(image_file) as img:
            img.convert("RGB").save(file_dest, format = "JPEG", quality=85)

        return file_name