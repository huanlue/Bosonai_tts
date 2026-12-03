import os
import requests
from datetime import datetime, timezone

# BOSON_API_KEY = 'bai-B6KNYf6pVzq-7QyAVKsIylKEI4GaBoxD258UwBEPmCOavv24'
api_key = os.getenv("BOSON_API_KEY")

response = requests.post(
    "https://api.boson.ai/v1/audio/speech",
    headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    },
    json={
        "model": "higgs-tts-3.1",
        "input": "emm, what day is this today?",
        "voice": "mary",
        "response_format": "mp3",
        "language": "cmn",
        "normalize": True,
    },
)

print(response.status_code)
print(response.text if not response.ok else "认证成功，正在保存音频")

response.raise_for_status()

timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
filename = f"output/speech_utc_{timestamp}.mp3"
with open(filename, "wb") as f:
    f.write(response.content)

print("已保存 out.mp3")