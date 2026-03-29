from fastapi import APIRouter, HTTPException, Query
from app.services.explanation_service import generate_explanation
from app.services.weather_service import fetch_weather

router = APIRouter()

@router.get("/weather")
def get_weather(lat: float, lon: float, language: str = Query(default="en")):
    try:
        result = fetch_weather(lat, lon)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {
        "status": "success",
        "data": result,
        "explanation": generate_explanation("weather", result, language),
    }
