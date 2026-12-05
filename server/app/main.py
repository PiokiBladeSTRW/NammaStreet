# Main.py
from fastapi import FastAPI, Form, File, UploadFile

from server.app.manager import IssueManager

app = FastAPI()
manager = IssueManager()



@app.post("/api/issues")
def raise_issue(
    title: str = Form(...),
    category: str = Form(...),
    desc: str = Form(""),
    lat: float = Form(...),
    lng: float =  Form(...),
    image: UploadFile = File(...)
):  
    try:
        IssueManager.create_issue(title, desc, category, lat, lng, image.file)
    except:
        return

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