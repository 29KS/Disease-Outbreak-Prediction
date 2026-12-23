# import asyncio
# import logging
# from fastapi import APIRouter, HTTPException, Depends

# from ai_extension.schemas import AssessmentRequest
# from app.utils.role_guard import require_role
# from ai_extension.services.symptom_agent import extract_symptoms
# from ai_extension.services.model_adapter import predict_top, supported_symptoms
# from ai_extension.services.pubmed_agent import search_pubmed
# from ai_extension.services.weather_agent import get_weather_history
# from ai_extension.services.news_agent import search_outbreak_news
# from ai_extension.services.hospital_agent import find_nearby_hospitals
# from ai_extension.services.synthesis_agent import generate_differential, create_assessment

# logger = logging.getLogger(__name__)
# router = APIRouter(tags=["AI Disease Assessment"])


# @router.get("/symptoms")
# def get_symptoms(current_user: dict = Depends(require_role("USER"))):
#     try:
#         return {"symptoms": supported_symptoms()}
#     except Exception as exc:
#         logger.exception("Failed to load legacy model symptom list")
#         raise HTTPException(status_code=503,
#                             detail=f"Could not load symptom options ({type(exc).__name__}).")


# @router.post("/assessment")
# async def assess(request: AssessmentRequest,
#                  current_user: dict = Depends(require_role("USER"))):
#     if not request.description.strip() and not request.selected_symptoms:
#         raise HTTPException(status_code=400,
#                             detail="Enter a symptom description or select at least one symptom.")

#     # Gemini is the primary symptom extraction and assessment engine.
#     try:
#         extracted = await extract_symptoms(request.description, request.selected_symptoms)
#         differential = await generate_differential(
#             request.description, extracted, request.language
#         )
#     except ValueError as exc:
#         raise HTTPException(status_code=503, detail=str(exc))
#     except Exception as exc:
#         logger.exception("Gemini symptom assessment failed")
#         raise HTTPException(status_code=502,
#                             detail=f"Gemini symptom assessment failed ({type(exc).__name__}).")

#     conditions = differential.get("possible_conditions", [])
#     disease_names = [x["disease"] for x in conditions]

#     # Evidence retrieval runs independently and can fail without cancelling the assessment.
#     research_task = search_pubmed(extracted.get("present_symptoms", []), disease_names)
#     weather_task = get_weather_history(request.location, days=56)
#     news_task = search_outbreak_news(request.location, disease_names)
#     research, weather, news = await asyncio.gather(
#         research_task, weather_task, news_task, return_exceptions=True
#     )
#     if isinstance(research, Exception):
#         logger.exception("PubMed retrieval failed", exc_info=research)
#         research = {"available": False, "records": [],
#                     "message": f"PubMed retrieval unavailable ({type(research).__name__})."}
#     if isinstance(weather, Exception):
#         logger.exception("Weather retrieval failed", exc_info=weather)
#         weather = {"available": False, "daily": [],
#                    "message": f"Weather retrieval unavailable ({type(weather).__name__})."}
#     if isinstance(news, Exception):
#         logger.exception("News retrieval failed", exc_info=news)
#         news = {"available": False, "articles": [],
#                 "message": f"News retrieval unavailable ({type(news).__name__})."}

#     # Final synthesis uses symptom differential + external evidence only.
#     try:
#         explanation = await create_assessment(
#             request.description, extracted, differential,
#             research, weather, news, request.language
#         )
#         synthesis_status = "available"
#     except Exception as exc:
#         logger.exception("Gemini evidence synthesis failed")
#         explanation = {
#             "summary": differential.get("summary", "Evidence synthesis is currently unavailable."),
#             "most_supported_possibility": None,
#             "possible_conditions": [
#                 {**item, "evidence_support_score": item.get("symptom_match_score", 0),
#                  "evidence_basis": ["Gemini symptom assessment only"],
#                  "evidence_limitations": "External evidence synthesis failed; score is not a probability."}
#                 for item in conditions
#             ],
#             "weather_assessment": weather.get("message", "Unavailable."),
#             "outbreak_assessment": news.get("message", "Unavailable."),
#             "research_findings": [],
#             "precautions": ["Seek qualified medical advice for persistent or worsening symptoms."],
#             "when_to_seek_care": "Seek emergency care for severe or sudden symptoms.",
#             "limitations": f"Evidence synthesis unavailable ({type(exc).__name__}).",
#             "score_note": "Scores are qualitative and not calibrated probabilities."
#         }
#         synthesis_status = "degraded"

#     # Legacy model statistics are isolated and run only after AI synthesis; their output
#     # is not included in any Gemini prompt or AI ranking calculation.
#     model_symptoms = extracted.get("present_symptoms", [])
#     try:
#         existing_model = await asyncio.to_thread(predict_top, model_symptoms)
#         model_status = "available" if existing_model.get("available") else "partial"
#     except Exception as exc:
#         logger.exception("Legacy model statistics failed")
#         existing_model = {"available": False, "predictions": [],
#                           "score_note": f"Legacy model statistics unavailable ({type(exc).__name__})."}
#         model_status = "unavailable"

#     hospitals = await find_nearby_hospitals(weather, request.location)
#     return {
#         "normalized_symptoms": extracted.get("present_symptoms", []),
#         "symptom_extraction": extracted,
#         "ai_assessment": explanation,
#         "medical_research": research,
#         "weather_evidence": weather,
#         "outbreak_news": news,
#         "nearby_healthcare": hospitals,
#         "existing_model": existing_model,
#         "agent_status": {
#             "gemini_symptom_assessment": "available",
#             "pubmed_retrieval": "available" if research.get("available") else "unavailable",
#             "56_day_weather": "available" if weather.get("available") else "unavailable",
#             "regional_news_discovery": "available" if news.get("available") else "unavailable",
#             "nearby_healthcare_lookup": "available" if hospitals.get("available") else "unavailable",
#             "evidence_synthesis": synthesis_status,
#             "legacy_ml_statistics_only": model_status
#         },
#         "location_context": request.location,
#         "disclaimer": (
#             "DiseaseSense is an academic health-information prototype, not a diagnostic device. "
#             "Evidence support scores are qualitative and are not medical probabilities. "
#             "News and weather are contextual signals, not proof of disease or outbreak. "
#             "Do not delay professional or emergency care based on this result."
#         )
#     }



import asyncio
import logging
from fastapi import APIRouter, HTTPException, Depends

from ai_extension.schemas import AssessmentRequest
from app.utils.role_guard import require_role
from ai_extension.services.symptom_agent import extract_symptoms
from ai_extension.services.model_adapter import predict_top, supported_symptoms
from ai_extension.services.pubmed_agent import search_pubmed
from ai_extension.services.weather_agent import get_weather_history
from ai_extension.services.news_agent import search_outbreak_news
from ai_extension.services.hospital_agent import find_nearby_hospitals
from ai_extension.services.synthesis_agent import generate_differential, create_assessment

logger = logging.getLogger(__name__)
router = APIRouter(tags=["AI Disease Assessment"])


@router.get("/symptoms")
def get_symptoms(current_user: dict = Depends(require_role("USER"))):
    try:
        return {"symptoms": supported_symptoms()}
    except Exception as exc:
        logger.exception("Failed to load legacy model symptom list")
        raise HTTPException(status_code=503,
                            detail=f"Could not load symptom options ({type(exc).__name__}).")


@router.post("/assessment")
async def assess(request: AssessmentRequest,
                 current_user: dict = Depends(require_role("USER"))):
    if not request.description.strip() and not request.selected_symptoms:
        raise HTTPException(status_code=400,
                            detail="Enter a symptom description or select at least one symptom.")

    # Gemini is the primary symptom extraction and assessment engine.
    try:
        extracted = await extract_symptoms(request.description, request.selected_symptoms)
        differential = await generate_differential(
            request.description, extracted, request.language
        )
    except ValueError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception as exc:
        logger.exception("Gemini symptom assessment failed")
        raise HTTPException(status_code=502,
                            detail=f"Gemini symptom assessment failed ({type(exc).__name__}).")

    conditions = differential.get("possible_conditions", [])
    disease_names = [x["disease"] for x in conditions]

    # Evidence retrieval runs independently and can fail without cancelling the assessment.
    research_task = search_pubmed(extracted.get("present_symptoms", []), disease_names)
    weather_task = get_weather_history(request.location, days=56)
    news_task = search_outbreak_news(request.location, disease_names)
    research, weather, news = await asyncio.gather(
        research_task, weather_task, news_task, return_exceptions=True
    )
    if isinstance(research, Exception):
        logger.exception("PubMed retrieval failed", exc_info=research)
        research = {"available": False, "records": [],
                    "message": f"PubMed retrieval unavailable ({type(research).__name__})."}
    if isinstance(weather, Exception):
        logger.exception("Weather retrieval failed", exc_info=weather)
        weather = {"available": False, "daily": [],
                   "message": f"Weather retrieval unavailable ({type(weather).__name__})."}
    if isinstance(news, Exception):
        logger.exception("News retrieval failed", exc_info=news)
        news = {"available": False, "articles": [],
                "message": f"News retrieval unavailable ({type(news).__name__})."}

    # Final synthesis uses symptom differential + external evidence only.
    try:
        explanation = await create_assessment(
            request.description, extracted, differential,
            research, weather, news, request.language
        )
        synthesis_status = "available"
    except Exception as exc:
        logger.exception("Gemini evidence synthesis failed")
        explanation = {
            "summary": differential.get("summary", "Evidence synthesis is currently unavailable."),
            "most_supported_possibility": None,
            "possible_conditions": [
                {**item, "evidence_support_score": item.get("symptom_match_score", 0),
                 "evidence_basis": ["Gemini symptom assessment only"],
                 "evidence_limitations": "External evidence synthesis failed; score is not a probability."}
                for item in conditions
            ],
            "weather_assessment": weather.get("message", "Unavailable."),
            "outbreak_assessment": news.get("message", "Unavailable."),
            "research_findings": [],
            "precautions": ["Seek qualified medical advice for persistent or worsening symptoms."],
            "when_to_seek_care": "Seek emergency care for severe or sudden symptoms.",
            "limitations": f"Evidence synthesis unavailable ({type(exc).__name__}).",
            "score_note": "Scores are qualitative and not calibrated probabilities."
        }
        synthesis_status = "degraded"

    # Legacy model statistics are isolated and run only after AI synthesis; their output
    # is not included in any Gemini prompt or AI ranking calculation.
    model_symptoms = extracted.get("present_symptoms", [])
    try:
        existing_model = await asyncio.to_thread(predict_top, model_symptoms)
        model_status = "available" if existing_model.get("available") else "partial"
    except Exception as exc:
        logger.exception("Legacy model statistics failed")
        existing_model = {"available": False, "predictions": [],
                          "score_note": f"Legacy model statistics unavailable ({type(exc).__name__})."}
        model_status = "unavailable"

    hospitals = await find_nearby_hospitals(weather, request.location)
    return {
        "normalized_symptoms": extracted.get("present_symptoms", []),
        "symptom_extraction": extracted,
        "ai_assessment": explanation,
        # Keep abstracts/full-text excerpts on the server for internal synthesis,
        # but do not send copyrighted article text to the dashboard/client.
        "medical_research": {
            **research,
            "records": [
                {key: value for key, value in record.items()
                 if key not in {"abstract", "full_text_excerpt"}}
                for record in (research.get("records") or [])
            ],
        },
        "weather_evidence": weather,
        "outbreak_news": news,
        "nearby_healthcare": hospitals,
        "existing_model": existing_model,
        "agent_status": {
            "gemini_symptom_assessment": "available",
            "pubmed_retrieval": "available" if research.get("available") else "unavailable",
            "56_day_weather": "available" if weather.get("available") else "unavailable",
            "regional_news_discovery": "available" if news.get("available") else "unavailable",
            "nearby_healthcare_lookup": "available" if hospitals.get("available") else "unavailable",
            "evidence_synthesis": synthesis_status,
            "legacy_ml_statistics_only": model_status
        },
        "location_context": request.location,
        "disclaimer": (
            "DiseaseSense is an academic health-information prototype, not a diagnostic device. "
            "Evidence support scores are qualitative and are not medical probabilities. "
            "News and weather are contextual signals, not proof of disease or outbreak. "
            "Do not delay professional or emergency care based on this result."
        )
    }

