from datetime import datetime
from sqlalchemy import Column,Integer,String,DateTime
from app.database import Base
class ApiClient(Base):
    __tablename__="api_clients"
    id=Column(Integer,primary_key=True)
    name=Column(String(120),nullable=False)
    api_key=Column(String(160),unique=True,index=True,nullable=False)
    requests_per_window=Column(Integer,default=10)
    window_seconds=Column(Integer,default=60)
    created_at=Column(DateTime,default=datetime.utcnow)
class RequestLog(Base):
    __tablename__="request_logs"
    id=Column(Integer,primary_key=True)
    client_name=Column(String(120),index=True)
    path=Column(String(500))
    method=Column(String(12))
    status_code=Column(Integer)
    latency_ms=Column(Integer,default=0)
    created_at=Column(DateTime,default=datetime.utcnow)
