import httpx
async def forward(base,path,method,headers,body):
    blocked={"host","authorization","x-api-key","content-length","connection"}
    safe={k:v for k,v in headers.items() if k.lower() not in blocked}
    async with httpx.AsyncClient(timeout=15,follow_redirects=False) as c:
        return await c.request(method,base.rstrip("/")+"/"+path.lstrip("/"),headers=safe,content=body)
