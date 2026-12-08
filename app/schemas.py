from datetime import datetime
from pydantic import BaseModel,ConfigDict,Field
class ClientCreate(BaseModel):
    name:str=Field(min_length=2,max_length=120)
    requests_per_window:int=Field(default=10,ge=1,le=100000)
    window_seconds:int=Field(default=60,ge=1,le=86400)
class ClientOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int
    name:str
    api_key:str
    requests_per_window:int
    window_seconds:int
    created_at:datetime
