"""
FESTIVALOS — Focused College Festival Planner & Dynamic Disruption Engine.
5,000 Attendees · 50 Volunteers · 10 Venues · 30 Events · INR 5,00,000 Remaining
"""
from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import datetime, timezone
import json
import logging
import time
from typing import List

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

import config  # noqa: F401
from config import settings
from database.seed import seed_database_if_empty
from database.session import SessionLocal

from api.digital_twin_routes import router as digital_twin_router
from api.optimization_routes import router as optimization_router
from api.planner_routes import router as planner_router


class LiveWebSocketManager:
    def __init__(self) -> None:
        self.connections: List[WebSocket] = []
        self.seq: int = 0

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
    title="FESTIVALOS — College Festival Planner API",
    description="OR-Tools CP-SAT Dynamic Festival Scheduling, Ordered Disruption Updates, 100-Point Case Scorer & 3D Campus Graphic",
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

app.include_router(planner_router)
app.include_router(optimization_router)
app.include_router(digital_twin_router)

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
        and request.url.path.startswith(("/api/planner", "/api/optimization"))
        and ws_manager.connections
    ):
        ws_manager.seq += 1
        await ws_manager.broadcast({
            "seq": ws_manager.seq,
            "event": "state_updated",
            "path": request.url.path,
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
        "product": "FESTIVALOS",
        "solver": "Google OR-Tools CP-SAT",
    }


@app.websocket("/ws/live")
async def live_websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        await websocket.send_text(json.dumps({"seq": ws_manager.seq, "event": "connected"}))
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)
