from fastapi import APIRouter, Query
from app.services.crop_service import predict_crop
from app.services.explanation_service import generate_explanation
from app.schemas.crop_schema import CropInput

router = APIRouter()

@router.post("/crop")
def get_crop(data: CropInput, language: str = Query(default="en")):
    result = predict_crop(data.dict())

    return {
        "crop": result,
        "explanation": generate_explanation(
            "crop",
            {"crop": result, "inputs": data.dict()},
            language,
        ),
    }
