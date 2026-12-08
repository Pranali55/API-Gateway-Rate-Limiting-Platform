import secrets
from fastapi import APIRouter,Depends,Header,HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func,desc
from app.database import get_db
from app.models import ApiClient,RequestLog
from app.schemas import ClientCreate,ClientOut
router=APIRouter(prefix="/admin",tags=["admin"])
def admin_auth(x_admin_token:str|None=Header(default=None)):
    if x_admin_token!="admin-demo-token": raise HTTPException(401,"Invalid admin token")
@router.post("/clients",response_model=ClientOut,dependencies=[Depends(admin_auth)])
def create_client(p:ClientCreate,db:Session=Depends(get_db)):
    c=ApiClient(name=p.name,api_key="gw_"+secrets.token_urlsafe(24),requests_per_window=p.requests_per_window,window_seconds=p.window_seconds)
    db.add(c); db.commit(); db.refresh(c); return c
@router.get("/clients",response_model=list[ClientOut],dependencies=[Depends(admin_auth)])
def clients(db:Session=Depends(get_db)): return db.query(ApiClient).order_by(desc(ApiClient.created_at)).all()
@router.get("/metrics",dependencies=[Depends(admin_auth)])
def metrics(db:Session=Depends(get_db)):
    total=db.query(func.count(RequestLog.id)).scalar() or 0
    blocked=db.query(func.count(RequestLog.id)).filter(RequestLog.status_code==429).scalar() or 0
    avg=db.query(func.avg(RequestLog.latency_ms)).scalar() or 0
    rows=db.query(RequestLog).order_by(desc(RequestLog.created_at)).limit(25).all()
    return {"total_requests":total,"rate_limited_requests":blocked,"average_latency_ms":round(float(avg),2),
    "recent":[{"client_name":r.client_name,"path":r.path,"method":r.method,"status_code":r.status_code,"latency_ms":r.latency_ms,"created_at":r.created_at.isoformat()} for r in rows]}
