from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from app.core.config import settings
from app.db.database import engine, Base, SessionLocal
from app.routers import auth, pages, dashboard, admin, notifications

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Ocean Nexus",
    description="Premium futuristic platform built on FastAPI, PostgreSQL, Redis, and Tailwind.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

templates = Jinja2Templates(directory="templates")
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])
app.include_router(notifications.router, prefix="/api/notifications", tags=["notifications"])
app.include_router(pages.router, tags=["pages"])

@app.middleware("http")
async def log_requests(request: Request, call_next):
    response = await call_next(request)
    return response

@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/landing")

@app.websocket("/ws/notifications")
async def websocket_endpoint(websocket: WebSocket):
    await notifications.manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await notifications.manager.broadcast(f"👋 {data}")
    except WebSocketDisconnect:
        await notifications.manager.disconnect(websocket)
