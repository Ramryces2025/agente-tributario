from fastapi import APIRouter

from app.api.v1.endpoints import admin, documents, episodes, feedback, health, research

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(documents.router, prefix="/documents", tags=["documents"])
api_router.include_router(research.router, prefix="/research", tags=["research"])
api_router.include_router(episodes.router, prefix="/episodes", tags=["episodes"])
api_router.include_router(feedback.router, prefix="/feedback", tags=["feedback"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
