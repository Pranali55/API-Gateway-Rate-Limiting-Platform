from app.services.limiter import MemoryLimiter
def test_quota_enforced():
    x=MemoryLimiter()
    assert x.allow("a",2,60)[0]
    assert x.allow("a",2,60)[0]
    assert x.allow("a",2,60)[0] is False
def test_client_isolation():
    x=MemoryLimiter(); x.allow("a",1,60)
    assert x.allow("b",1,60)[0]
