
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.simulation import router as simulation_router

app = FastAPI(
    title="TwinGrid API",
    description="AI-Assisted EV Battery Digital Twin",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/")
def home():
    return {
        "message": "TwinGrid Backend Running"
    }

app.include_router(
    simulation_router,
    prefix="/api",
    tags=["Simulation"]
)
