"""
FESTIVALOS AI — FastAPI Application Entrypoint & Live WebSocket Hub.
Plan Smarter. Respond Faster. Run Perfect Festivals.
"""
from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import datetime, timezone
import json
import logging
import time
from typing import List

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from sqlalchemy import text
from fastapi.middleware.cors import CORSMiddleware

import config  # noqa: F401 — initializes sys.path for optimization-engine and ai-engine
from config import settings
from database.seed import seed_database_if_empty
from database.session import SessionLocal

from api.ai_routes import router as ai_router
from api.analytics_routes import router as analytics_router
from api.auth_routes import router as auth_router
from api.crisis_routes import router as crisis_router
from api.dashboard_routes import router as dashboard_router
from api.digital_twin_routes import router as digital_twin_router
from api.festival_routes import router as festival_router
from api.intelligence_routes import router as intelligence_router
from api.judge_routes import router as judge_router
from api.optimization_routes import router as optimization_router
from api.simulation_routes import router as simulation_router


class LiveWebSocketManager:
    def __init__(self) -> None:
        self.connections: List[WebSocket] = []

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        self.connections.append(ws)

    def disconnect(self, ws: WebSocket) -> None:
        if ws in self.connections:
            self.connections.remove(ws)

    async def broadcast(self, message: dict) -> None:
        dead: List[WebSocket] = []
        payload = json.dumps(message, default=str)
        for conn in self.connections:
            try:
                await conn.send_text(payload)
            except Exception:
                dead.append(conn)
        for d in dead:
            self.disconnect(d)


ws_manager = LiveWebSocketManager()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    db = SessionLocal()
    try:
        seed_database_if_empty(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="FESTIVALOS AI API",
    description="AI-Powered Festival Operations, OR-Tools CP-SAT Optimization, Multi-Crisis Recovery & 3D Digital Twin",
    version=settings.app_version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(dashboard_router)
app.include_router(festival_router)
app.include_router(optimization_router)
app.include_router(crisis_router)
app.include_router(simulation_router)
app.include_router(ai_router)
app.include_router(digital_twin_router)
app.include_router(analytics_router)
app.include_router(intelligence_router)
app.include_router(judge_router)



logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s [%(name)s] %(message)s")
logger = logging.getLogger("festivalos.api")


@app.middleware("http")
async def structured_request_logging(request: Request, call_next):
    t0 = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as exc:
        logger.exception("Unhandled error on %s %s: %s", request.method, request.url.path, exc)
        return JSONResponse(status_code=500, content={"error": "internal_server_error", "detail": str(exc)})
    ms = round((time.perf_counter() - t0) * 1000.0, 1)
    logger.info("%s %s -> %s (%.1fms)", request.method, request.url.path, response.status_code, ms)
    if (
        request.method in ("POST", "PATCH", "PUT", "DELETE")
        and 200 <= response.status_code < 300
        and any(request.url.path.startswith(pfx) for pfx in ("/api/crisis", "/api/judge", "/api/events", "/api/festivals", "/api/optimization", "/api/registrations", "/api/ai", "/api/resources", "/api/volunteers"))
        and ws_manager.connections
    ):
        ws_manager.seq = getattr(ws_manager, "seq", 0) + 1
        sched_ver = 1
        try:
            from models.entities import Festival
            with SessionLocal() as _db:
                f = _db.query(Festival).filter(Festival.id == 1).first()
                if f:
                    sched_ver = f.current_schedule_version
        except Exception:
            pass
        approval_st = "approved" if "/decide" in request.url.path else ("proposed" if "run-recovery" in request.url.path or "/crisis/trigger" in request.url.path else "live")
        await ws_manager.broadcast({
            "seq": ws_manager.seq,
            "event": "state_updated",
            "entity_id": request.url.path.split("/")[-1],
            "path": request.url.path,
            "method": request.method,
            "scenario_id": 1,
            "schedule_version": sched_ver,
            "approval_status": approval_st,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
    return response


@app.get("/api/health")
def health_check():
    db_ok = False
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
            db_ok = True
    except Exception as exc:
        logger.error("DB health check failed: %s", exc)
    return {
        "status": "operational" if db_ok else "degraded",
        "database_connected": db_ok,
        "product": "FESTIVALOS AI",
        "version": settings.app_version,
        "solver": "Google OR-Tools CP-SAT",
    }


@app.websocket("/ws/live")
async def live_operations_ws(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        await websocket.send_text(json.dumps({"event": "connected", "product": "FESTIVALOS AI"}))
        while True:
            msg = await websocket.receive_text()
            if msg == "ping":
                await websocket.send_text(json.dumps({"event": "pong"}))
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)