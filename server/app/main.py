# Main.py
from fastapi import FastAPI

app = FastAPI()

@app.post("/api/issues")
def raise_issue():
    pass

@app.get("/api/issues")
def fetch_issue():
    pass