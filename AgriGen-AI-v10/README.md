# AgriGen AI v10 — Smart Farm Command Center

A responsive Flask web app for farmers. One page that adapts to phones, tablets and desktops, with dark and light themes.

## What's new in v10
- Real weather straight from Open-Meteo (free, no key): your browser fetches it directly, with the Flask /api/weather route as a backup
- Refreshes by itself every 15 minutes and when you come back to the page, with an "updated at" time and a Refresh now button
- 📍 My location button for weather at your exact spot (needs location permission)
- Sensor twin uses real soil moisture, soil temperature, air temperature and humidity for your area (from a weather model, not a field sensor); canopy NDVI stays a practice number
- Irrigation planner fills in today's temperature and rain automatically (your own edits are kept)
- Pages that cannot reach the internet, such as the claude.ai preview, clearly show "Demo data"

## What's new in v9
- Plain-language help in every section: "What is this?", short "How to use" steps, and a fold-out "Words you will see" list (N-P-K, Kc, mm, maund, break-even price, humidity, disease pressure and more)
- 🔊 on every help box reads it aloud for farmers who prefer listening
- Short hints under confusing inputs (rain, soil, yield, price, cost) and larger, easier-to-read labels
- ❔ button in the header hides or shows the help, and remembers the choice

## What's new in v8
- Professional button system: one consistent height, clear primary and outline styles, press feedback, focus rings for keyboard users, and a loading spinner on Check weather and Ask
- Quick-action menu with Ctrl+K / ⌘K (or the ⌘K button), plus keys 1 to 8 to jump straight to a tool
- Farm diary cost field with a running "Season spend" total
- Print-ready layout (Ctrl+P in the Flask app) and a skip-to-content link for keyboard and screen-reader users

## What's new in v7
- Field briefing after every weather check: a disease-pressure radar (low, moderate or high, from humidity, temperature and rain) and an irrigation hint that combines the rain forecast with the last irrigation in your farm diary
- Read aloud: 🔊 buttons speak advisor answers, the crop brief and the field briefing
- Field soundscape: the 🔈 button plays wind that follows the live wind speed, plus rain when rain is forecast
- Humid days fill the field with drifting mist; on phones, "Take a leaf photo" opens the camera for the leaf scanner

## What's new in v6
- Weather-synced field: after a weather check the wheat sways with the live wind speed, rain falls when rain is forecast, and a toast confirms the sync
- Night mode on the hero card after 7 pm (moon and twinkling stars), scroll depth on the sun and plant, a pulse on live sensor readings, a sprout burst when you add a diary entry
- Touch the screen to part the wheat, tilt your phone to steer the wind, and feel a light tap on buttons (Android)
- Device fit: bottom tab bar on phones, layouts for small phones, tablets, landscape phones and large monitors, a section progress rail on wide screens, lighter animation on low-power devices

## What's new in v5
- The field design and animations from the earlier AgriGen files are back: sprout loader, a living wheat field that sways with your cursor and scrolling, letter-by-letter headline, scroll reveals, 3D tilt, magnetic buttons with ripples, running-light card borders, HUD corners, decoding section labels and a live clock
- Every v4 tool works exactly as before

## What's new in v4
- Farm toolkit: a land converter (acre, kanal, marla, murabba, hectare, sq metre, sq foot) and a farm diary that keeps your sowing, irrigation, spray and harvest records on this device, with "last irrigation / spray" reminders
- Spray-window check in Weather: good, caution or avoid, from wind, rain chance and heat
- Season countdown on every crop: days until its sowing and harvest windows open
- Your light/dark choice is remembered; the mic shows when it is listening and uses your device language
- The leaf scanner also works when the page is hosted as a single link

## What's new in v3
- "Command center" interface: animated network background, glass cards, spotlight hover, scroll-spy navigation
- Fully responsive: fluid layout, 44 px touch targets, notch-safe on phones, respects "reduce motion"
- Crop intelligence: 8 crops with soil, water, care tips, nutrient-demand bars and a sowing/harvest calendar
- Smart irrigation planner: daily water need, litres per day, weekly volume, watering interval
- Profit simulator: revenue, cost, profit, break-even price, bad-season and good-season scenarios
- Live sensor twin (simulated): soil moisture, temperature, humidity, NDVI, pump and auto-irrigation
- Leaf scanner: colour analysis in the browser that marks yellow and brown areas (adds a Gemini explanation when a key is set)
- Weather advisor: live Open-Meteo forecast with field suggestions
- Farm advisor chat with voice input: uses Gemini when a key is set, otherwise a built-in rules engine
- Server: `/api/health`, upload-size limit, security headers

## Run on Windows
1. Install Python 3.10 or newer.
2. Extract this ZIP, open the `AgriGen-AI-v10` folder in VS Code, and open the terminal.
3. Copy and paste these commands:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python app.py
```

4. Open http://127.0.0.1:5000 in your browser.

Optional: to turn on Gemini AI answers, open `.env`, set `GEMINI_API_KEY=your_real_key`, then stop and restart `python app.py`.

## Important
- Irrigation numbers, profit starter values and the crop calendar are planning aids, not guarantees. Replace the starter values with your own and confirm dates locally.
- Leaf scans and AI answers cannot confirm a disease. Do not apply pesticide or fertilizer from them alone; follow product labels, soil tests and your local agriculture extension officer.

## Structure
```text
AgriGen-AI-v10/
├── app.py
├── templates/index.html
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```
