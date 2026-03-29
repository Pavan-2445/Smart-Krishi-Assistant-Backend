import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import auth, crop, disease, weather

load_dotenv()


def _parse_cors_origins() -> list[str]:
    raw_origins = os.getenv('BACKEND_CORS_ORIGINS', '')
    origins = [origin.strip() for origin in raw_origins.split(',') if origin.strip()]
    if origins:
        return origins
    return [
        'http://localhost:5173',
        'http://127.0.0.1:5173',
    ]


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=_parse_cors_origins(),
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

app.include_router(auth.router)
app.include_router(crop.router)
app.include_router(weather.router)
app.include_router(disease.router)


@app.get('/')
def root():
    return {'message': 'API is running'}
