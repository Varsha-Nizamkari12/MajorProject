# KrishiMitra_API_ML_Dynamic_Realistic.py

import os
import pickle
import random
import base64
from io import BytesIO

import pandas as pd
import requests
from gtts import gTTS
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier

app = FastAPI(title="KrishiMitra API - Realistic ML Powered")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- Models ----------------
class FertilizerRequest(BaseModel):
    crop: str
    soil: str
    lang: str = "en"

class LoanRequest(BaseModel):
    age: int
    land_holding: float
    lang: str = "en"

class CropCalendarRequest(BaseModel):
    season: str
    lang: str = "en"

# ---------------- Helper ----------------
def text_to_b64_audio(text: str, lang="en"):
    tts_lang = "hi" if lang == "bho" else lang
    try:
        tts = gTTS(text=text, lang=tts_lang)
    except:
        tts = gTTS(text=text, lang="en")
    audio_bytes = BytesIO()
    tts.write_to_fp(audio_bytes)
    audio_bytes.seek(0)
    return base64.b64encode(audio_bytes.read()).decode()

# ---------------- Translations ----------------
PHRASES = {
    "en": {
        "welcome": "Welcome to KrishiMitra!",
        "fertilizer": "For {crop} in {soil} soil, use balanced fertilizer at 50kg/acre.",
        "loan_none": "You are currently not eligible for any schemes.",
        "loan_some": "You are eligible for: {schemes}",
        "calendar": {
            "Rabi": "Sow Wheat, Mustard, and Barley.",
            "Kharif": "Sow Rice, Maize, and Soybean.",
            "Zaid": "Sow Watermelon, Cucumber, and Pumpkins."
        },
        "mandi_prices": "Mandi Prices",
        "city_not_found": "City {city} not found.",
        "weather_error": "Could not fetch weather data."
    },
    "hi": {
        "welcome": "कृषि मित्र में आपका स्वागत है!",
        "fertilizer": "{crop} के लिए {soil} मिट्टी में, 50kg/एकड़ संतुलित उर्वरक उपयोग करें।",
        "loan_none": "आप वर्तमान में किसी भी योजना के लिए पात्र नहीं हैं।",
        "loan_some": "आप इन योजनाओं के लिए पात्र हैं: {schemes}",
        "calendar": {
            "Rabi": "गेहूं, सरसों और जौ बोएँ।",
            "Kharif": "चावल, मक्का और सोयाबीन बोएँ।",
            "Zaid": "तरबूज, खीरा और कद्दू बोएँ।"
        },
        "mandi_prices": "मंडी कीमतें",
        "city_not_found": "शहर {city} नहीं मिला।",
        "weather_error": "मौसम डेटा प्राप्त नहीं किया जा सका।"
    }
}

# ---------------- Crop Translations ----------------
CROP_TRANSLATIONS = {
    "en": {"Wheat":"Wheat","Rice":"Rice","Maize":"Maize","Tomato":"Tomato","Potato":"Potato","Onion":"Onion"},
    "hi": {"Wheat":"गेहूँ","Rice":"चावल","Maize":"मक्का","Tomato":"टमाटर","Potato":"आलू","Onion":"प्याज़"}
}

# ---------------- ML Dynamic Setup ----------------
MODEL_FILE = "fertilizer_model_realistic.pkl"

def train_realistic_model():
    # Extended realistic dataset (~50 entries)
    data = pd.DataFrame([
        ["Wheat","Loamy","NPK 20:20:0"], ["Wheat","Sandy","Urea"],
        ["Rice","Clay","NPK 16:16:8"], ["Rice","Loamy","Urea"],
        ["Maize","Loamy","NPK 10:26:26"], ["Maize","Sandy","DAP"],
        ["Tomato","Loamy","NPK 20:20:0"], ["Tomato","Sandy","NPK 14:14:14"],
        ["Potato","Sandy","NPK 12:32:16"], ["Potato","Clay","NPK 18:18:18"],
        ["Onion","Loamy","Urea"], ["Onion","Sandy","NPK 14:14:14"],
        ["Soybean","Loamy","NPK 20:10:10"], ["Soybean","Clay","DAP"],
        ["Mustard","Loamy","NPK 16:16:16"], ["Mustard","Sandy","NPK 10:10:10"],
        ["Barley","Loamy","Urea"], ["Barley","Sandy","NPK 12:12:12"],
        ["Cotton","Loamy","NPK 15:15:15"], ["Cotton","Sandy","DAP"],
        ["Sugarcane","Loamy","NPK 20:10:10"], ["Sugarcane","Clay","NPK 16:16:8"],
        ["Chili","Loamy","NPK 19:19:19"], ["Chili","Sandy","Urea"],
        ["Cucumber","Loamy","NPK 12:12:12"], ["Cucumber","Sandy","NPK 10:10:10"],
        ["Pumpkin","Loamy","NPK 18:18:18"], ["Pumpkin","Clay","NPK 14:14:14"],
        ["Watermelon","Loamy","NPK 20:20:0"], ["Watermelon","Sandy","NPK 12:12:12"],
        ["Lettuce","Loamy","NPK 16:16:16"], ["Lettuce","Sandy","NPK 10:10:10"],
        ["Carrot","Loamy","NPK 14:14:14"], ["Carrot","Clay","NPK 12:12:12"],
        ["Beetroot","Loamy","NPK 12:12:12"], ["Beetroot","Sandy","Urea"],
        ["Brinjal","Loamy","NPK 18:18:18"], ["Brinjal","Sandy","NPK 14:14:14"],
        ["Okra","Loamy","NPK 20:20:0"], ["Okra","Sandy","NPK 16:16:16"],
        ["Fenugreek","Loamy","NPK 12:12:12"], ["Fenugreek","Clay","Urea"],
        ["Millet","Loamy","NPK 16:16:16"], ["Millet","Sandy","NPK 10:10:10"],
        ["Peas","Loamy","NPK 10:10:10"], ["Peas","Sandy","NPK 12:12:12"],
        ["GreenGram","Loamy","NPK 14:14:14"], ["GreenGram","Clay","DAP"],
        ["BlackGram","Loamy","NPK 18:18:18"], ["BlackGram","Sandy","Urea"]
    ], columns=["crop","soil","fertilizer"])
    
    data["feature_text"] = data["crop"] + " " + data["soil"]
    
    vectorizer = TfidfVectorizer()
    X = vectorizer.fit_transform(data["feature_text"])
    y = data["fertilizer"]
    
    model = RandomForestClassifier()
    model.fit(X, y)
    
    # Save model
    with open(MODEL_FILE, "wb") as f:
        pickle.dump({"model": model, "vectorizer": vectorizer}, f)
    
    return model, vectorizer

# Load or train
if os.path.exists(MODEL_FILE):
    with open(MODEL_FILE, "rb") as f:
        data = pickle.load(f)
        model = data["model"]
        vectorizer = data["vectorizer"]
else:
    model, vectorizer = train_realistic_model()

# ---------------- Fertilizer Endpoint ----------------
@app.post("/fertilizer")
def fertilizer_ml(req: FertilizerRequest):
    lang = req.lang if req.lang in PHRASES else "en"
    feature_text = f"{req.crop} {req.soil}"
    
    try:
        X_input = vectorizer.transform([feature_text])
        pred_fert = model.predict(X_input)[0]
        text = f"For {req.crop} in {req.soil} soil, use {pred_fert} at 50kg/acre."
    except:
        template = PHRASES[lang]["fertilizer"]
        text = template.format(crop=req.crop, soil=req.soil)
    
    audio_b64 = text_to_b64_audio(text, lang)
    return {"recommendation": text, "audio_b64": audio_b64}

# ---------------- Other Endpoints ----------------
@app.get("/welcome_audio")
def welcome_audio(lang: str = "en"):
    text = PHRASES.get(lang, PHRASES["en"])["welcome"]
    audio_b64 = text_to_b64_audio(text, lang)
    return {"audio_b64": audio_b64}

@app.post("/loan")
def loan(req: LoanRequest):
    lang = req.lang if req.lang in PHRASES else "en"
    schemes = []
    if req.age >= 18: schemes.append("KCC")
    if req.land_holding < 5: schemes.append("PM-KISAN")
    text = PHRASES[lang]["loan_none"] if not schemes else PHRASES[lang]["loan_some"].format(schemes=", ".join(schemes))
    audio_b64 = text_to_b64_audio(text, lang)
    return {"result": text, "audio_b64": audio_b64}

@app.post("/crop_calendar")
def crop_calendar(req: CropCalendarRequest):
    lang = req.lang if req.lang in PHRASES else "en"
    cal = PHRASES[lang]["calendar"].get(req.season, "No data for this season.")
    audio_b64 = text_to_b64_audio(cal, lang)
    return {"result": cal, "audio_b64": audio_b64}

@app.get("/mandi")
def mandi_prices(lang: str = "en"):
    lang = lang if lang in CROP_TRANSLATIONS else "en"
    data_en = {crop: f"₹{random.randint(800,2500)}/qtl" for crop in CROP_TRANSLATIONS["en"]}
    translated = {CROP_TRANSLATIONS[lang].get(k,k): v for k,v in data_en.items()}
    heading = PHRASES[lang]["mandi_prices"]
    return {"heading": heading, "data": translated}

OPENWEATHER_API_KEY = "78974fa9f2f68c38df404b89a780ba0d"

@app.get("/weather")
def weather(city: str, lang: str = "en"):
    lang = lang if lang in PHRASES else "en"
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}&units=metric"
    try:
        res = requests.get(url, timeout=10).json()
        if res.get("cod") != 200:
            msg = PHRASES[lang]["city_not_found"].format(city=city)
            audio_b64 = text_to_b64_audio(msg, lang)
            return {"error": msg, "audio_b64": audio_b64}
        temp = res["main"]["temp"]
        humidity = res["main"]["humidity"]
        weather_desc = res["weather"][0]["description"]
        alert_text = f"Temperature: {temp}°C, Weather: {weather_desc}, Humidity: {humidity}%"
        audio_b64 = text_to_b64_audio(alert_text, lang)
        return {"temp": temp, "weather": weather_desc, "humidity": humidity, "audio_b64": audio_b64, "alert_text": alert_text}
    except:
        msg = PHRASES[lang]["weather_error"]
        audio_b64 = text_to_b64_audio(msg, lang)
        return {"error": msg, "audio_b64": audio_b64}

