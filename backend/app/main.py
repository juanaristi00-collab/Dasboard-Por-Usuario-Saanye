from contextlib import asynccontextmanager
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.v1.analytic import router as analytic_router
from app.api.v1.ventas   import router as ventas_router
from app.core.database   import close_pool

# Rutas para el frontend (local)
_FRONTEND     = Path(__file__).parent.parent.parent / "frontend"
_STATIC_DIR   = _FRONTEND
_DASHBOARD    = _FRONTEND / "index.html"

# ── CORS ──────────────────────────────────────────────────────────────────────
_FRONTEND_URL = os.getenv("FRONTEND_URL", "https://dashboard-vendedoras-ad.vercel.app")
_ALLOWED_ORIGINS = [
    "*", # Permitir todo para el video local
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await close_pool()


app = FastAPI(
    title="Saanye CRM API (Modo Video)",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── API routes ────────────────────────────────────────────────────────────────
app.include_router(ventas_router,   prefix="/api/v1/ventas",     tags=["Ventas"])
app.include_router(analytic_router, prefix="/api/v1/analytics",  tags=["Analytics"])

# ── Static files — Solo para el video local ──────────────────────────────────
app.mount("/static", StaticFiles(directory=str(_STATIC_DIR)), name="static")

# ── UI ────────────────────────────────────────────────────────────────────────
@app.get("/", include_in_schema=False)
async def serve_dashboard():
    return FileResponse(str(_DASHBOARD))

@app.get("/admin", include_in_schema=False)
async def serve_admin():
    return FileResponse(str(_FRONTEND / "admin.html"))

@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok", "mode": "video"}


