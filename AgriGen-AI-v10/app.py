import os, base64, json
from flask import Flask, send_from_directory, request, jsonify
import requests
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 9 * 1024 * 1024  # reject oversized uploads early
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

CROP_LIBRARY = {
    "wheat": {"season":"Rabi", "soil":"Well-drained loam or clay-loam soil", "water":"Keep soil moist during crown-root initiation, tillering, and flowering; avoid waterlogging.", "tips":"Use certified seed, prepare a fine seedbed, control weeds early, and follow local soil-test fertilizer recommendations."},
    "cotton": {"season":"Kharif", "soil":"Deep, well-drained loam to clay-loam soil", "water":"Avoid both drought stress and standing water, especially during flowering and boll development.", "tips":"Use locally recommended varieties, monitor whitefly and pink bollworm, remove crop residues, and scout fields weekly."},
    "rice": {"season":"Kharif", "soil":"Clay or clay-loam soils with good water-holding capacity", "water":"Manage irrigation carefully; use locally recommended alternate wetting and drying where suitable.", "tips":"Use healthy seedlings, transplant at recommended spacing, keep fields level, and monitor weeds and stem borers."},
    "maize": {"season":"Kharif/Spring", "soil":"Fertile, well-drained loam soil", "water":"Critical stages include knee-high growth, tasseling, silking, and grain filling.", "tips":"Plant at the locally recommended spacing, keep the field weed-free early, and scout for fall armyworm."},
    "sugarcane": {"season":"Long-duration", "soil":"Deep, fertile, well-drained loam soil", "water":"Needs regular moisture; avoid prolonged waterlogging and adjust irrigation to weather and soil.", "tips":"Use healthy setts, maintain row spacing, earth up when advised, and monitor borers and red rot."},
    "tomato": {"season":"Cool season / locally variable", "soil":"Well-drained fertile soil rich in organic matter", "water":"Water consistently at the root zone; avoid wetting foliage and sudden moisture swings.", "tips":"Stake plants, rotate crops, remove diseased leaves, and monitor whitefly, fruit borer, and blights."},
    "potato": {"season":"Rabi in many Punjab areas", "soil":"Loose, well-drained sandy-loam soil", "water":"Maintain even moisture during tuber initiation and bulking; avoid waterlogging.", "tips":"Use certified seed tubers, earth up properly, rotate fields, and watch for late blight."},
    "chickpea": {"season":"Rabi", "soil":"Well-drained loam to sandy-loam soil", "water":"Generally needs less irrigation; avoid excess moisture and waterlogging.", "tips":"Use disease-free seed, rotate crops, monitor pod borer, and use soil-test-based nutrients."}
}

def gemini_generate(prompt, image_part=None):
    if not GEMINI_API_KEY:
        return None
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    parts = [{"text": prompt}]
    if image_part:
        parts.append({"inline_data": {"mime_type": image_part["mime"], "data": image_part["data"]}})
    config = {"temperature": 0.4, "maxOutputTokens": 2048}
    if "2.5-flash" in GEMINI_MODEL:  # thinking tokens count toward the limit and were cutting answers off
        config["thinkingConfig"] = {"thinkingBudget": 0}
    payload = {"contents": [{"parts": parts}], "generationConfig": config}
    try:
        r = requests.post(url, json=payload, headers={"x-goog-api-key": GEMINI_API_KEY}, timeout=60)
        r.raise_for_status()
        data = r.json()
        text = "".join(p.get("text", "") for p in data["candidates"][0]["content"].get("parts", [])).strip()
        return text or "The AI returned an empty answer. Try rephrasing your question."
    except Exception as e:
        return f"AI service could not complete the request ({type(e).__name__}). Check your API key, model access, and internet connection."

@app.route("/")
def home():
    return send_from_directory(app.template_folder, "index.html")

@app.route("/api/health")
def health():
    return jsonify(ok=True, app="agrigen", ai=bool(GEMINI_API_KEY))

@app.after_request
def security_headers(r):
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["Referrer-Policy"] = "no-referrer"
    return r

@app.route("/api/crops")
def crops():
    return jsonify(sorted(CROP_LIBRARY.keys()))

@app.route("/api/crop-info", methods=["POST"])
def crop_info():
    d = request.get_json(silent=True) or {}
    crop = (d.get("crop") or "").lower().strip()
    location = d.get("location", "your area")
    stage = d.get("stage", "not specified")
    question = d.get("question", "").strip()
    if crop not in CROP_LIBRARY:
        return jsonify(error="Please choose a crop from the list."), 400
    info = CROP_LIBRARY[crop]
    prompt = f"""You are AgriGen AI, a cautious agriculture information assistant. Give practical, clear advice for a farmer in {location}.
Crop: {crop}. Growth stage: {stage}. Farmer's question: {question or 'Give a crop care overview.'}
Include: immediate actions, irrigation, nutrition, pest/disease scouting, and what to verify locally. Do not invent exact pesticide doses or fertilizer rates. Ask the farmer to follow local agriculture department and product-label guidance. Use short headings and simple language."""
    ai = gemini_generate(prompt)
    return jsonify(crop=crop.title(), season=info["season"], soil=info["soil"], water=info["water"],
                   tips=info["tips"], generated=ai, mode="AI" if ai else "Knowledge base")

@app.route("/api/weather")
def weather():
    place = request.args.get("place", "Multan").strip() or "Multan"
    try:
        geo = requests.get("https://geocoding-api.open-meteo.com/v1/search",
                           params={"name": place, "count": 1, "language": "en", "format": "json"}, timeout=15)
        geo.raise_for_status()
        results = geo.json().get("results", [])
        if not results:
            return jsonify(error="Location not found. Try a nearby city name."), 404
        loc = results[0]
        wx = requests.get("https://api.open-meteo.com/v1/forecast",
                          params={"latitude": loc["latitude"], "longitude": loc["longitude"],
                                  "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
                                  "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum",
                                  "timezone": "auto", "forecast_days": 3}, timeout=15)
        wx.raise_for_status()
        data = wx.json()
        current = data.get("current", {})
        daily = data.get("daily", {})
        rain = current.get("precipitation", 0) or 0
        temp = current.get("temperature_2m")
        advice = []
        if rain > 0.5: advice.append("Rain is being recorded now. Check field drainage and postpone unnecessary irrigation.")
        elif temp is not None and temp >= 35: advice.append("Hot conditions: check soil moisture early morning and avoid midday field operations where possible.")
        else: advice.append("Check soil moisture before irrigating; do not irrigate by calendar alone.")
        if current.get("wind_speed_10m", 0) and current["wind_speed_10m"] >= 20:
            advice.append("Wind is elevated. Avoid spraying; follow label and local advisory conditions.")
        advice.append("Forecasts can change. Confirm conditions at the field before irrigation or spraying.")
        return jsonify(place=", ".join(filter(None, [loc.get("name"), loc.get("admin1"), loc.get("country")])), current=current, daily=daily, advice=advice)
    except Exception as e:
        return jsonify(error=f"Weather service unavailable: {type(e).__name__}. Check your internet connection."), 502

@app.route("/api/disease", methods=["POST"])
def disease():
    if "image" not in request.files:
        return jsonify(error="Please upload a clear crop-leaf or plant photo."), 400
    f = request.files["image"]
    if not f.filename:
        return jsonify(error="No image selected."), 400
    raw = f.read()
    if len(raw) > 8 * 1024 * 1024:
        return jsonify(error="Image is too large. Please use an image under 8 MB."), 400
    mime = f.mimetype or "image/jpeg"
    if not mime.startswith("image/"):
        return jsonify(error="Please upload an image file."), 400
    prompt = """Examine this crop photo as an agricultural information assistant. Describe visible symptoms and list possible causes, but do not claim a certain diagnosis from one photo. Mention what additional views or field observations would help distinguish causes. Give low-risk immediate steps (isolate affected plants if practical, avoid overhead watering if leaf disease is suspected, clean tools), and advise contacting a local agriculture extension officer for confirmation before applying any pesticide. Do not provide chemical dosage. If the photo is unclear or not a plant, say so."""
    encoded = base64.b64encode(raw).decode("utf-8")
    ai = gemini_generate(prompt, {"mime": mime, "data": encoded})
    if ai:
        return jsonify(result=ai, mode="AI image explanation")
    return jsonify(result="Image received. To enable image-based AI explanations, add your Gemini API key to the .env file and restart the app. Meanwhile, compare symptoms with your provincial agriculture department's crop disease guides and ask an extension officer to confirm before treatment.", mode="Setup required")

@app.route("/api/guidance", methods=["POST"])
def guidance():
    d = request.get_json(silent=True) or {}
    prompt = f"""You are AgriGen AI, a practical farming assistant for Pakistan. Answer simply and safely.
Location: {d.get('location','Pakistan')}
Crop: {d.get('crop','not specified')}
Growth stage: {d.get('stage','not specified')}
Question: {d.get('question','')}
Give actionable steps and explain uncertainty. Do not invent pesticide doses, exact fertilizer rates, or guaranteed yield claims. Recommend soil testing and local extension advice for chemical decisions."""
    ai = gemini_generate(prompt)
    if ai:
        return jsonify(answer=ai, mode="AI")
    return jsonify(answer="AI generation is not configured yet. Add GEMINI_API_KEY in your .env file. In the meantime, use the Crop Library and Weather Advisor for general information, and confirm field-specific fertilizer or pesticide decisions with your local agriculture extension office.", mode="Setup required")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=os.getenv("FLASK_DEBUG","false").lower()=="true")
