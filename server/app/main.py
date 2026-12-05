# Main.py
from fastapi import FastAPI, Form, File, UploadFile, HTTPException
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from server.app.manager import IssueManager

app = FastAPI()
manager = IssueManager()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path(__file__).parent.parent.parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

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
        manager.create_issue(title, desc, category, lat, lng, image.file)
        return {"status":"ok"}
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")

@app.get("/api/issues")
def fetch_issue(
    ward: int | None  = None,
    category: str | None = None,
    status: str | None = None,
    corp: str| None = None,
    sort: str = "Newest"
):
    return IssueManager.fetch_issues(ward, category, status, corp, sort)


@app.patch("/api/issues/{issue_id}/status")
def change_status(
    issue_id: int, 
    status: str):

    if not manager.update_status(issue_id, status):
        raise HTTPException(status_code=404, detail="Issue not found")
    
    return {"status": "ok"}

@app.get("/api/wards/scores")
def ward_scores():
    return manager.get_ward_scores()