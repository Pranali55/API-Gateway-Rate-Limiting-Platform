from pathlib import Path
from fastapi import FastAPI,Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.database import Base,engine
from app.routers import admin,gateway
Base.metadata.create_all(bind=engine)
app=FastAPI(title="API Gateway & Rate Limiting Platform",version="1.0.0")
BASE=Path(__file__).resolve().parent
app.mount("/static",StaticFiles(directory=BASE/"static"),name="static")
templates=Jinja2Templates(directory=BASE/"templates")
app.include_router(admin.router); app.include_router(gateway.router)
@app.get("/",response_class=HTMLResponse)
def home(request:Request): return templates.TemplateResponse("index.html",{"request":request})
@app.get("/health")
def health(): return {"status":"ok"}
