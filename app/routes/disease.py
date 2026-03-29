from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.services.disease_service import predict_disease
from app.services.explanation_service import generate_explanation

router = APIRouter(prefix="/disease", tags=["Disease Detection"])


@router.post("/")
async def detect_disease(file: UploadFile = File(...), language: str = Form(default="en")):
    try:
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")

        image_bytes = await file.read()

        if len(image_bytes) > 1 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Image too large (max 1MB)")

        result = predict_disease(image_bytes)
        explanation_payload = {
            "status": result.get("status"),
            "disease": result.get("data", {}).get("disease", result.get("message", "Unknown")),
            "confidence": result.get("data", {}).get("confidence", "--"),
        }
        result["explanation"] = generate_explanation("disease", explanation_payload, language)

        return result

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
