"""
API routes package
"""
from fastapi import APIRouter
from .transactions import router as transactions_router
from .sar import router as sar_router
from .versions import router as versions_router
from .detection import router as detection_router
from .export import router as export_router
from .reasoning import router as reasoning_router
from .alerts import router as alerts_router

# Create main API router
api_router = APIRouter()

# Include all routers
api_router.include_router(transactions_router)
api_router.include_router(sar_router)
api_router.include_router(versions_router)
api_router.include_router(detection_router)
api_router.include_router(export_router)
api_router.include_router(reasoning_router)
api_router.include_router(alerts_router)

__all__ = ["api_router"]
