import time,uuid
from collections import defaultdict,deque
from threading import Lock
class MemoryLimiter:
    def __init__(self): self.data=defaultdict(deque); self.lock=Lock()
    def allow(self,key,limit,window):
        now=time.time(); cutoff=now-window
        with self.lock:
            q=self.data[key]
            while q and q[0]<=cutoff: q.popleft()
            if len(q)>=limit: return False,0,max(1,int(window-(now-q[0])))
            q.append(now); return True,limit-len(q),0
class RedisLimiter:
    LUA="""
    local k=KEYS[1]; local now=tonumber(ARGV[1]); local win=tonumber(ARGV[2]); local lim=tonumber(ARGV[3])
    redis.call('ZREMRANGEBYSCORE',k,0,now-win)
    local n=redis.call('ZCARD',k)
    if n>=lim then
      local first=redis.call('ZRANGE',k,0,0,'WITHSCORES')
      local retry=win
      if first[2] then retry=math.max(1,math.ceil((tonumber(first[2])+win-now)/1000)) end
      redis.call('EXPIRE',k,math.ceil(win/1000)); return {0,0,retry}
    end
    redis.call('ZADD',k,now,ARGV[4]); redis.call('EXPIRE',k,math.ceil(win/1000))
    return {1,lim-n-1,0}
    """
    def __init__(self,url):
        import redis
        self.r=redis.Redis.from_url(url,decode_responses=True); self.r.ping(); self.script=self.r.register_script(self.LUA)
    def allow(self,key,limit,window):
        x=self.script(keys=[f"gw:rate:{key}"],args=[int(time.time()*1000),window*1000,limit,str(uuid.uuid4())])
        return bool(int(x[0])),int(x[1]),int(x[2])
_memory=MemoryLimiter(); _redis=None; _checked=False
def get_limiter(url):
    global _redis,_checked
    if not _checked:
        try: _redis=RedisLimiter(url)
        except Exception: _redis=None
        _checked=True
    return _redis or _memory
