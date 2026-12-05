# Main.py
from fastapi import FastAPI, Form, File, UploadFile
from pathlib import Path
import uuid, shutil
import server.app.logic as logic

app = FastAPI()
imgVerify = logic.ImageVerifier()

@app.post("/api/issues")
def raise_issue(
    title: str = Form(...),
    category: str = Form(...),
    lat: float = Form(...),
    lng: float =  Form(...),
    image: UploadFile = File(...)
):

    if( not imgVerify.is_valid_image(image.file, lat, lng)):
        return -1


    pass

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