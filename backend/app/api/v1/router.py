from fastapi import APIRouter

from app.api.v1.endpoints import companies, health, media_tasks, script_documents, script_generation

api_router = APIRouter()
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(companies.router, prefix="/companies", tags=["Companies"])
api_router.include_router(
    script_generation.router,
    prefix="/script-generation",
    tags=["Script Generation"],
)
api_router.include_router(
    script_documents.router,
    prefix="/script-documents",
    tags=["Script Documents"],
)
api_router.include_router(media_tasks.router, prefix="/media-tasks", tags=["Media Tasks"])
