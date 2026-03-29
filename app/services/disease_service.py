import requests
import os
from dotenv import load_dotenv
from PIL import Image
import io

load_dotenv()

API_URL = "https://router.huggingface.co/hf-inference/models/linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification"

HEADERS = {
    "Authorization": f"Bearer {os.getenv('HF_API_KEY')}",
    "Content-Type": "image/jpeg"
}

# 🔥 Image compression (VERY IMPORTANT)
def compress_image(image_bytes):
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    image = image.resize((224, 224))

    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=70)

    return buffer.getvalue()


def predict_disease(image_bytes):
    try:
        # ✅ Compress image before sending
        image_bytes = compress_image(image_bytes)

        response = requests.post(
            API_URL,
            headers=HEADERS,
            data=image_bytes,
            timeout=30  # 🔥 Prevent hanging
        )

        # 🔴 Model loading (cold start)
        if response.status_code == 503:
            return {
                "status": "error",
                "message": "Model is loading, try again in a few seconds"
            }

        # 🔴 API failure
        if response.status_code != 200:
            return {
                "status": "error",
                "message": "HuggingFace API failed",
                "details": response.text
            }

        data = response.json()

        # 🔴 Invalid response
        if not isinstance(data, list) or len(data) == 0:
            return {
                "status": "error",
                "message": "Invalid response from model"
            }

        top = data[0]
        confidence = round(top["score"], 2)
        disease = top["label"]

        # 🔥 Confidence filter
        if confidence < 0.5:
            return {
                "status": "success",
                "data": {
                    "disease": "Uncertain",
                    "confidence": confidence,
                    "message": "Upload a clearer leaf image"
                }
            }

        return {
            "status": "success",
            "data": {
                "disease": disease,
                "confidence": confidence
            }
        }

    except requests.exceptions.RequestException:
        return {
            "status": "error",
            "message": "Network issue or timeout. Try again."
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }