
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.config import (
    PROJECT_NAME,
    PROJECT_VERSION,
    DEBUG,
)

from backend.app.api.properties import router as properties_router
from backend.app.api.predictions import router as predictions_router
from backend.app.api.analytics import router as analytics_router


app = FastAPI(
    title=f"{PROJECT_NAME} API",
    description="AI-Powered Dubai Real Estate Intelligence Platform",
    version=PROJECT_VERSION,
    debug=DEBUG,
)


# Allow communication with the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(properties_router)
app.include_router(predictions_router)
app.include_router(analytics_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to EstateIQ!",
        "project": PROJECT_NAME,
        "version": PROJECT_VERSION,
        "status": "Running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": PROJECT_NAME,
    }
