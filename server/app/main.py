# Main.py
from fastapi import FastAPI, Form, File, UploadFile
from pathlib import Path
from PIL import Image
import uuid

from server.app.manager import IssueManager
import server.app.logic as logic

app = FastAPI()
imgVerify = logic.ImageVerifier()
manager = IssueManager()

BASE_DIR = Path(__file__).parent.parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"

@app.post("/api/issues")
def raise_issue(
    title: str = Form(...),
    category: str = Form(...),
    desc: str = Form(""),
    lat: float = Form(...),
    lng: float =  Form(...),
    image: UploadFile = File(...)
):  

    if( not imgVerify.is_valid_image(image.file, lat, lng)):
        return -1
    
    file_name = f"{uuid.uuid4().hex}.jpg"
    file_dest = UPLOAD_DIR / file_name

    image.file.seek(0)
    with Image.open(image.file) as img:
        img.convert("RGB").save(file_dest, format = "JPEG", quality=85)

    IssueManager.create_issue(title, desc, category, lat, lng, f"/uploads/{file_name}")

@app.get("/api/issues")
def fetch_issue(
    ward: int | None  = None,
    category: str | None = None,
    status: str | None = None,
    corp: str| None = None,
    sort: str = "Newest"
):
    # Fetch All data based on the filters, into a JSON, arranged based on sort into arra of JSONS
    pass