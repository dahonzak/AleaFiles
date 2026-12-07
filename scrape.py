import asyncio
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import edge_tts

# Official NWS gridpoint for Washington, D.C. (Sterling/Baltimore office: LWX, grid 96,70)
NWS_URL = "https://api.weather.gov/gridpoints/LWX/96,70/forecast"
HEADERS = {
    "User-Agent": "(AleaRadio, https://dahonzak.github.io/AleaFiles/)",
    "Accept": "application/geo+json"
}

def get_weather():
    req = urllib.request.Request(NWS_URL, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as res:
        data = json.loads(res.read().decode("utf-8"))
    
    # Grab the current forecast period (e.g., "Today", "Tonight")
    period = data["properties"]["periods"][0]
    name = period["name"]
    temp = period["temperature"]
    unit = period["temperatureUnit"]
    short = period["shortForecast"]
    return f"{name} in Washington, D.C.: {short}, around {temp}°{unit}."

def get_headline():
    url = "https://feeds.npr.org/1001/rss.xml"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as res:
        root = ET.fromstring(res.read())
        item = root.find("./channel/item/title")
        return item.text.strip() if item is not None else "nothing much happened today"

def get_next_dc_hour():
    dc_now = datetime.now(ZoneInfo("America/New_York"))
    next_hour = (dc_now + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
    return next_hour.strftime("%I:00 %p").lstrip("0")

async def generate_dj_audio(weather, headline):
    upcoming_time = get_next_dc_hour()
    script = (
        f"It's {upcoming_time} in Washington, D.C., and you're listening to Alea. "
        f"The weather is currently: {weather} "
        f"In the news: {headline}. "
        f"Now let's get back to the music."
    )
    communicate = edge_tts.Communicate(script, voice="en-US-AndrewNeural", rate="-15%")
    await communicate.save("dj_break.mp3")

data = {
    "updated": datetime.now(timezone.utc).isoformat(),
    "weather": get_weather(),
    "headline": re.sub(r':.*', '', get_headline())
}

with open("feed.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)

print("Updated feed.json:", data)

try:
    asyncio.run(generate_dj_audio(data["weather"], data["headline"]))
    print("Generated dj_break.mp3 for", get_next_dc_hour())
except Exception as e:
    print(f"TTS generation skipped: {e}")