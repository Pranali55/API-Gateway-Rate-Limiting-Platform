import os,time
from fastapi import APIRouter,Depends,Header,Request,HTTPException,Response
from sqlalchemy.orm import Session
from app.config import REDIS_URL,DEMO_API_KEY,RATE_LIMIT_REQUESTS,RATE_LIMIT_WINDOW_SECONDS
from app.database import get_db
from app.models import ApiClient,RequestLog
from app.services.limiter import get_limiter
from app.services.proxy import forward
router=APIRouter(prefix="/gateway",tags=["gateway"])
@router.api_route("/{path:path}",methods=["GET","POST","PUT","PATCH","DELETE"])
async def proxy(path:str,request:Request,x_api_key:str|None=Header(default=None),db:Session=Depends(get_db)):
    started=time.perf_counter()
    client=db.query(ApiClient).filter_by(api_key=x_api_key).first() if x_api_key else None
    if client: name,limit,window=client.name,client.requests_per_window,client.window_seconds
    elif x_api_key==DEMO_API_KEY: name,limit,window="Demo client",RATE_LIMIT_REQUESTS,RATE_LIMIT_WINDOW_SECONDS
    else: raise HTTPException(401,"Missing or invalid API key")
    allowed,remaining,retry=get_limiter(REDIS_URL).allow(x_api_key,limit,window)
    if not allowed:
        db.add(RequestLog(client_name=name,path="/"+path,method=request.method,status_code=429,latency_ms=0)); db.commit()
        return Response('{"detail":"Rate limit exceeded"}',429,media_type="application/json",headers={"Retry-After":str(retry),"X-RateLimit-Limit":str(limit),"X-RateLimit-Remaining":"0"})
    try:
        upstream=await forward(os.getenv("UPSTREAM_BASE_URL","https://httpbin.org"),path,request.method,dict(request.headers),await request.body())
        status=upstream.status_code
        response=Response(upstream.content,status_code=status,headers={k:v for k,v in upstream.headers.items() if k.lower() in {"content-type","cache-control"}})
    except Exception:
        status=502; response=Response('{"detail":"Upstream service unavailable"}',502,media_type="application/json")
    elapsed=int((time.perf_counter()-started)*1000)
    db.add(RequestLog(client_name=name,path="/"+path,method=request.method,status_code=status,latency_ms=elapsed)); db.commit()
    response.headers["X-RateLimit-Limit"]=str(limit); response.headers["X-RateLimit-Remaining"]=str(remaining)
    return response
