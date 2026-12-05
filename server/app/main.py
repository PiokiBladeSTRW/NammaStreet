# Main.py
from fastapi import FastAPI, Form, File, UploadFile

app = FastAPI()

@app.post("/api/issues")
def raise_issue(
    title: str = Form(...),
    category: str = Form(...),
    lat: float = Form(...),
    lng: float =  Form(...),
    image: UploadFile = File(...)
):
    # Fetch Full Image and verify EXIF data
    # If Verified Push onto DB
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