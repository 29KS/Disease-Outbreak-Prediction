
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

import logging

logger = logging.getLogger(__name__)


from app.services.recommendation_service import (
    get_disease_recommendations
)
from app.utils.role_guard import require_role


router = APIRouter(
    prefix="/recommendations",
    tags=["Disease Recommendations"]
)


class RecommendationRequest(BaseModel):
    disease: str = Field(min_length=1, max_length=100)
    symptoms: list[str] = Field(min_length=1, max_length=50)


@router.post("/")
def get_recommendations(
    request: RecommendationRequest,
    current_user: dict = Depends(require_role("USER"))
):
   
    try:
        return get_disease_recommendations(
            disease=request.disease,
            symptoms=request.symptoms
        )
    except ValueError as e:
        logger.exception("Recommendation configuration error")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.exception("Gemini recommendation generation failed")
        raise HTTPException(
            status_code=502,
            detail=f"Recommendation generation failed: {type(e).__name__}"
        )

