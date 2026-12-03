import os
import requests
from pathlib import Path
from datetime import datetime

api_key = os.environ.get("BOSON_API_KEY", "").strip()
if not api_key:
    raise RuntimeError("请先设置 BOSON_API_KEY")

with open(
    r"C:\Users\20624\PycharmProjects\Draft\Bosonai_tts\voice_info\voice_id.txt",
    encoding="utf-8",
) as f:
    voice_id = f.read().strip()

response = requests.post(
    "https://api.boson.ai/v1/audio/speech",
    headers={"Authorization": f"Bearer {api_key}"},
    json={
        "model": "higgs-tts-3.1",
        "input": "優しさも仕草も何もかも嘘でも、思うように信じたものを選ぼう、戸惑いだって有るよ、それでも教えてよ。",
        "voice": voice_id,
        "language": "jpn",
        "response_format": "mp3",
    },
    timeout=(10, 180),
)

'''
language:
中文	cmn，也接受 zho
英语	eng
日语	jpn
韩语	kor
法语	fra
德语	deu
西班牙语	spa'''


if not response.ok:
    print(response.text)
    response.raise_for_status()

output_dir = Path(
    r"C:\Users\20624\PycharmProjects\Draft\Bosonai_tts\output"
)
output_dir.mkdir(parents=True, exist_ok=True)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
output_file = output_dir / f"amiya_clone_{timestamp}.mp3"
output_file.write_bytes(response.content)

print("已保存:", output_file)