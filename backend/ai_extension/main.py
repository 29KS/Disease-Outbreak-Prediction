import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from ai_extension.routes.assessment import router as assessment_router
from ai_extension.services.model_adapter import model_status

app = FastAPI(
    title="DiseaseSense AI Assessment Extension",
    version="2.0.0",
    description="Gemini-led symptom assessment with independent research, weather, news and legacy ML statistics."
)

origins = [
    item.strip()
    for item in os.getenv("AI_EXTENSION_ALLOWED_ORIGINS", "http://localhost:4200,http://127.0.0.1:4200").split(",")
    if item.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)
app.include_router(assessment_router, prefix="/api")


@app.get("/")
def root():
    return {"service": "DiseaseSense AI Assessment Extension",
            "version": "2.0.0", "docs": "/docs", "health": "/health"}


@app.get("/health")
def health():
    return {"status": "ok", "legacy_model_statistics_adapter": model_status()}
