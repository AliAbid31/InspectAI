from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.configure import settings
from app.api.v1.endpoints import inspect

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="High Performance API for the quality control and industrial vision."
)

app.include_router(inspect.router, prefix=settings.API_V1_STR, tags=["Inspection"])

@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "device": settings.DEVICE}