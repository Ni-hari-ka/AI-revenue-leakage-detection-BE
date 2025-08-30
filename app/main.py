from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.middleware import SlowAPIMiddleware
from app.api.routes import router as api_router
from app.core.settings import settings
from app.core.limiter import limiter
from app.core.csrf import CSRFMiddleware
from app.models.base import engine, Base

app = FastAPI(title="Revenue Leakage Detection - Auth Service", version="1.0.0")

app.add_middleware(
	CORSMiddleware,
	allow_origins=settings.cors_allow_origins,
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)
app.add_middleware(CSRFMiddleware)
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

@app.on_event("startup")
async def on_startup():
	async with engine.begin() as conn:
		await conn.run_sync(Base.metadata.create_all)

app.include_router(api_router, prefix="/api")

@app.get("/health")
def health_check():
	return {"status": "ok"}
