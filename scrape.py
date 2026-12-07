import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

CITY = "Washington+DC"  # Change to your city (use + for spaces, e.g. "New+York")

def get_weather():
    url = f"https://wttr.in/{CITY}?format=%C+%t"
    req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
    with urllib.request.urlopen(req, timeout=10) as res:
        return res.read().decode("utf-8").strip()

def get_headline():
    url = "https://feeds.npr.org/1001/rss.xml"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as res:
        root = ET.fromstring(res.read())
        item = root.find("./channel/item/title")
        return item.text.strip() if item is not None else "nothing much happened today"

data = {
    "updated": datetime.now(timezone.utc).isoformat(),
    "weather": get_weather(),
    "headline": get_headline()
}

with open("feed.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)

print("Updated feed.json:", data)