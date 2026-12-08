import os
DATABASE_URL=os.getenv("DATABASE_URL","sqlite:///./gateway.db")
REDIS_URL=os.getenv("REDIS_URL","redis://localhost:6379/0")
DEMO_API_KEY=os.getenv("DEMO_API_KEY","demo-key-change-me")
RATE_LIMIT_REQUESTS=int(os.getenv("RATE_LIMIT_REQUESTS","10"))
RATE_LIMIT_WINDOW_SECONDS=int(os.getenv("RATE_LIMIT_WINDOW_SECONDS","60"))
