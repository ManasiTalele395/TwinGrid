
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers.simulate import router as simulate_router
from app.config import settings
from app.routers import geometry, simulation


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-Assisted EV Battery Digital Twin API",
    version=settings.APP_VERSION,
)


# Frontend-backend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(geometry.router)
app.include_router(simulation.router)


@app.get("/")
def root():

    return {
        "message": "Welcome to TwinGrid API",
        "status": "running",
        "version": settings.APP_VERSION,
    }


@app.get("/api/health")
def health_check():

    return {
        "status": "ok",
        "message": "TwinGrid backend is running",
        "service": "FastAPI",
    }

app.include_router(
    simulate_router,
    prefix="/api",
    tags=["Simulation"]
)
