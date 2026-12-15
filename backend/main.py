
from fastapi import FastAPI

from backend.app.core.config import (
    PROJECT_NAME,
    PROJECT_VERSION,
    DEBUG
)

from backend.app.api.properties import router as properties_router

app = FastAPI(
    title=f"{PROJECT_NAME} API",
    description="AI-Powered Dubai Real Estate Intelligence Platform",
    version=PROJECT_VERSION,
    debug=DEBUG
)

app.include_router(properties_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to EstateIQ!",
        "project": PROJECT_NAME,
        "version": PROJECT_VERSION,
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": PROJECT_NAME
    }
