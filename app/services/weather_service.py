import requests
import os
import dotenv
dotenv.load_dotenv()

API_KEY = os.getenv("WEATHER_API_KEY")

def fetch_weather(lat: float, lon: float):
    url = f"http://api.weatherapi.com/v1/current.json?key={API_KEY}&q={lat},{lon}"
    response = requests.get(url)
    data = response.json()

    return {
        "temperature": data["current"]["temp_c"],
        "humidity": data["current"]["humidity"],
        "condition": data["current"]["condition"]["text"],
        "wind_speed": data["current"]["wind_kph"],
        "precipitation": data["current"]["precip_mm"]
    }