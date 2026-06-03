"""
RecruitAI Pro - FastAPI Backend
Main application entry point
"""
import os
import sys

# Add backend directory to path so imports work
sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

from routes.auth import router as auth_router
from routes.candidates import router as candidates_router
from routes.jobs import router as jobs_router
from routes.ranking import router as ranking_router
from routes.interviews import router as interviews_router
from routes.emails import router as emails_router
from routes.analytics import router as analytics_router

load_dotenv()

app = FastAPI(
    title="RecruitAI Pro API",
    description="AI-Powered Recruitment Automation Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.getenv("FRONTEND_URL", "http://localhost:8501"),
        "http://localhost:3000",
        "http://localhost:8501",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth_router)
app.include_router(candidates_router)
app.include_router(jobs_router)
app.include_router(ranking_router)
app.include_router(interviews_router)
app.include_router(emails_router)
app.include_router(analytics_router)


@app.get("/", tags=["Health"])
async def root():
    return {
        "app": "RecruitAI Pro",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
