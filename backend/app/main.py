from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.auth import router as auth_router
from app.routes.disease import router as disease_router
from app.routes.recommendation import router as recommendation_router

app = FastAPI(
    title="Early Disease Outbreak Detection API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router)
app.include_router(disease_router)
app.include_router(recommendation_router)


@app.get("/")
def home():

    return {

        "message": "API Running Successfully"

    }