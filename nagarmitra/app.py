# NagarMitra — municipal grievance API prototype
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import sqlite3, secrets, os
from datetime import datetime, timezone, timedelta
from contextlib import closing

app = FastAPI(title="NagarMitra prototype")
DB = os.environ.get("NAGARMITRA_DB", "nagarmitra.sqlite3")
CATEGORIES = {"Roads","Garbage","Water","Drainage","Streetlights","Footpaths","Sanitation","Trees","Infrastructure","Other"}
LOCALITIES = {"Kanjurmarg","Bhandup"}
def connect():
    db = sqlite3.connect(DB, timeout=10)
    db.row_factory = sqlite3.Row
    return db
def init():
    with closing(connect()) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS complaints (
        reference TEXT PRIMARY KEY, category TEXT NOT NULL, description TEXT NOT NULL,
        locality TEXT NOT NULL, latitude REAL NOT NULL, longitude REAL NOT NULL,
        status TEXT NOT NULL, created_at TEXT NOT NULL, due_at TEXT NOT NULL)""")
class Complaint(BaseModel):
    category: str
    description: str = Field(min_length=10,max_length=1000)
    locality: str
    latitude: float = Field(ge=18.8,le=19.4)
    longitude: float = Field(ge=72.7,le=73.1)
@app.get("/health")
def health():
    return {"status":"ok","mode":"local prototype"}
@app.post("/complaints",status_code=201)
def submit(data: Complaint):
    if data.category not in CATEGORIES or data.locality not in LOCALITIES:
        raise HTTPException(422,"Invalid category or locality")
    if len(data.description.strip()) < 10:
        raise HTTPException(422,"Description is too short")
    init()
    ref = "NM-"+secrets.token_hex(12).upper()
    now = datetime.now(timezone.utc)
    with closing(connect()) as db, db:
        db.execute("INSERT INTO complaints VALUES (?,?,?,?,?,?,?,?,?)",(ref,data.category,data.description.strip(),data.locality,data.latitude,data.longitude,"Submitted",now.isoformat(),(now+timedelta(days=3)).isoformat()))
    return {"reference":ref,"status":"Submitted"}
@app.get("/complaints/{reference}")
def track(reference: str):
    init()
    with closing(connect()) as db:
        row=db.execute("SELECT reference,category,locality,status,created_at,due_at FROM complaints WHERE reference=?",(reference,)).fetchone()
    if row is None:
        raise HTTPException(404,"Complaint not found")
    return dict(row)
@app.get("/statistics")
def statistics():
    init()
    with closing(connect()) as db:
        return {"total":db.execute("SELECT COUNT(*) FROM complaints").fetchone()[0]}

from pathlib import Path
from fastapi.responses import FileResponse
@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).with_name("index.html"))

# Public demonstration records are segregated from citizen submissions.
import random
from collections import Counter
DEMO_STATUSES=["Submitted","Under Review","Verified","Assigned","Work Order Created","In Progress","Inspection Required","Resolved","Closed","Escalated"]
def demo_records():
    rng=random.Random(311)
    cats=sorted(CATEGORIES)
    return [{"reference":f"DEMO-{i+1:04d}","category":cats[i%len(cats)],"locality":sorted(LOCALITIES)[i%2],"status":rng.choice(DEMO_STATUSES),"latitude":round(19.135+rng.uniform(-.012,.012),5),"longitude":round(72.937+rng.uniform(-.009,.009),5),"department":["Roads","Solid Waste","Water","Drainage","Electrical","Public Works"][i%6],"age_days":rng.randint(0,30)} for i in range(150)]
@app.get("/demo/records")
def demo():
    return {"synthetic":True,"records":demo_records()}
@app.get("/workspace",include_in_schema=False)
def workspace():
    return FileResponse(Path(__file__).with_name("workspace.html"))
