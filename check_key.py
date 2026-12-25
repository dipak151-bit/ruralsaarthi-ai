"""Run: python check_key.py  -  tells you whether your Gemini key works."""
import json, os, urllib.error, urllib.request
from app import load_env

load_env()
model = os.environ.get("GEMINI_MODEL", "gemini-flash-latest")
req = urllib.request.Request(
    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
    json.dumps({"contents": [{"parts": [{"text": "Reply with OK"}]}]}).encode(),
    {"Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "")})
try:
    urllib.request.urlopen(req, timeout=45).read()
    print("SUCCESS: your key works.")
except urllib.error.HTTPError as e:
    print("FAILED with error", e.code)
    print(e.read().decode(errors="replace")[:600])
except (urllib.error.URLError, TimeoutError) as e:
    print("Could not reach Google. Check your internet.", e)
