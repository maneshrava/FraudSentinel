"""Live simulator session API."""

from fastapi import APIRouter, Depends, HTTPException, Request

from ...database.services.demo_service import DemoSessionError
from ..dependencies import get_prediction_engine
from ..schemas import DemoSessionResponse, DemoSessionStartRequest
from ...prediction import PredictionEngine


router = APIRouter(tags=["Live Demo"])


def demo_manager(request: Request):
    manager = getattr(request.app.state, "demo_manager", None)
    if manager is None:
        raise HTTPException(status_code=503, detail="Demo session manager unavailable")
    return manager


@router.post("/api/v1/demo/sessions/start", response_model=DemoSessionResponse)
async def start_demo(
    request_body: DemoSessionStartRequest,
    request: Request,
):
    manager = demo_manager(request)
    try:
        result = manager.start(
            request_body.transactions_per_minute,
            request_body.batch_size,
        )
    except DemoSessionError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return DemoSessionResponse.model_validate(result)


@router.post("/api/v1/demo/sessions/{demo_id}/pause", response_model=DemoSessionResponse)
async def pause_demo(demo_id: str, request: Request):
    manager = demo_manager(request)
    try:
        result = await manager.pause(demo_id)
    except DemoSessionError as exc:
        raise HTTPException(status_code=404 if "not found" in str(exc).lower() else 409, detail=str(exc)) from exc
    return DemoSessionResponse.model_validate(result)


@router.post("/api/v1/demo/sessions/{demo_id}/resume", response_model=DemoSessionResponse)
async def resume_demo(demo_id: str, request: Request):
    manager = demo_manager(request)
    try:
        result = await manager.resume(demo_id)
    except DemoSessionError as exc:
        raise HTTPException(status_code=404 if "not found" in str(exc).lower() else 409, detail=str(exc)) from exc
    return DemoSessionResponse.model_validate(result)


@router.post("/api/v1/demo/sessions/{demo_id}/stop", response_model=DemoSessionResponse)
async def stop_demo(demo_id: str, request: Request):
    manager = demo_manager(request)
    try:
        result = await manager.stop(demo_id)
    except DemoSessionError as exc:
        raise HTTPException(status_code=404 if "not found" in str(exc).lower() else 409, detail=str(exc)) from exc
    return DemoSessionResponse.model_validate(result)


@router.post("/api/v1/demo/sessions/{demo_id}/reset", response_model=DemoSessionResponse)
async def reset_demo(demo_id: str, request: Request):
    manager = demo_manager(request)
    try:
        result = manager.reset(demo_id)
    except DemoSessionError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return DemoSessionResponse.model_validate(result)


@router.get("/api/v1/demo/sessions/{demo_id}", response_model=DemoSessionResponse)
async def get_demo(demo_id: str, request: Request):
    manager = demo_manager(request)
    try:
        result = manager.status(demo_id)
    except DemoSessionError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return DemoSessionResponse.model_validate(result)
