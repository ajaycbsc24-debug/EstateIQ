
from fastapi import FastAPI

from backend.app.core.config import (
    PROJECT_NAME,
    PROJECT_VERSION,
    DEBUG
)

# API routers
from backend.app.api.properties import router as properties_router
from backend.app.api.predictions import router as predictions_router


# Create FastAPI application
app = FastAPI(
    title=f"{PROJECT_NAME} API",
    description="AI-Powered Dubai Real Estate Intelligence Platform",
    version=PROJECT_VERSION,
    debug=DEBUG
)


# Register API routers
app.include_router(properties_router)
app.include_router(predictions_router)


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to EstateIQ!",
        "project": PROJECT_NAME,
        "version": PROJECT_VERSION,
        "status": "Running"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": PROJECT_NAME
    }
