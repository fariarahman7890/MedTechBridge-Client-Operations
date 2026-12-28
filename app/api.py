from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal
from fastapi import FastAPI,HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel,Field
from app.data import CATALOG,seed
from app.domain import match
from app.store import Store,NotFound,Conflict
DB=Path("medtech_demo.db")
@asynccontextmanager
async def lifespan(app):
    if not DB.exists(): seed(DB)
    yield
app=FastAPI(title="MedTechBridge | B2B operations",version="1.0",lifespan=lifespan)
class TicketRequest(BaseModel):
    client_id:str=Field(min_length=1,max_length=30)
    title:str=Field(min_length=3,max_length=120)
    category:Literal["software","integration","training","documentation","commercial"]
    impact:Literal["routine","degraded","operations_blocked"]
    owner:Literal["Support","Sales Engineering","Partner Success"]="Support"
class TransitionRequest(BaseModel):
    state:Literal["open","in_progress","waiting_client","resolved","closed"]
    version:int=Field(ge=1)
    actor:str=Field(default="Demo operator",min_length=1,max_length=60)
class Requirement(BaseModel):
    deployment:Literal["cloud","on_premise"]
    language:Literal["English","Mandarin","Arabic","French","Spanish","Bengali"]
    budget:int=Field(ge=0,le=1000000)
    features:list[Literal["api","audit","export","offline","training"]]=Field(min_length=1,max_length=5)
@app.get("/")
def index(): return FileResponse(Path(__file__).with_name("index.html"))
@app.get("/health")
def health(): return {"status":"ok","scope":"synthetic commercial support"}
@app.get("/clients")
def clients(): return Store(DB).clients()
@app.get("/tickets")
def tickets(state:str|None=None,region:str|None=None): return Store(DB).tickets(state,region)
@app.get("/metrics")
def metrics(): return Store(DB).metrics()
@app.post("/tickets",status_code=201)
def create(req:TicketRequest):
    try: return Store(DB).create(req.model_dump())
    except NotFound as exc: raise HTTPException(404,str(exc))
@app.post("/tickets/{tid}/transition")
def transition(tid:str,req:TransitionRequest):
    try: return Store(DB).transition(tid,req.state,req.version,req.actor)
    except NotFound as exc: raise HTTPException(404,str(exc))
    except Conflict as exc: raise HTTPException(409,str(exc))
@app.get("/tickets/{tid}/history")
def history(tid:str):
    try: return Store(DB).history(tid)
    except NotFound as exc: raise HTTPException(404,str(exc))
@app.get("/catalog")
def catalog(): return CATALOG
@app.post("/match")
def matches(req:Requirement): return match(req.model_dump(),CATALOG)
