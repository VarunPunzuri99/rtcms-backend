from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import bcrypt

# Patch bcrypt for passlib compatibility in Python 3.12+
if not hasattr(bcrypt, "__about__"):
    bcrypt.__about__ = type("About", (), {"__version__": bcrypt.__version__})

from app.core.config import settings
from app.api.v1.api import api_router

app = FastAPI(
    title="RTCMS API",
    description="Recurring Task & Client Management System API",
    version="1.0.0",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
async def root():
    return {"message": "Welcome to RTCMS API", "status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
