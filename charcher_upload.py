import json
import os
import requests
from pathlib import Path

api_key = os.environ.get("BOSON_API_KEY", "").strip()
if not api_key:
    raise RuntimeError("请先设置 BOSON_API_KEY")

reference_audio = Path(
    r"C:\Users\20624\PycharmProjects\Draft\Bosonai_tts"
    r"\arknight_voice\amiya_03\CN_003.wav"
)

if not reference_audio.is_file():
    raise FileNotFoundError(f"参考音频不存在: {reference_audio}")

reference_text = (
    "私の指輪が変わったように見える…ですか?やっぱりドクターには"
    "ごまかせませんね。そうです、ひとつはこの前壊れてしまいましたから。"
    "でも大丈夫ですよ、もうケルシー先生に新しいものに変えてもらいました。"
    "え?あの時倒れたのと関係してるか…ですか?ドクター、それは"
)

with reference_audio.open("rb") as audio_file:
    response = requests.post(
        "https://api.boson.ai/v1/audio/voices",
        headers={"Authorization": f"Bearer {api_key}"},
        files={
            "ref_audio": (
                reference_audio.name,
                audio_file,
                "audio/wav",
            )
        },
        data={
            "ref_text": reference_text,
            "title": "arknight_amiya_03",
        },
        timeout=(10, 180),
    )

print("HTTP:", response.status_code)

if not response.ok:
    print("响应:", response.text)
    response.raise_for_status()

result = response.json()
voice_id = result["voice_id"]

output_dir = Path(
    r"C:\Users\20624\PycharmProjects\Draft\Bosonai_tts\voice_info"
)
output_dir.mkdir(parents=True, exist_ok=True)

with (output_dir / "voice_info.json").open("w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

(output_dir / "voice_id.txt").write_text(voice_id, encoding="utf-8")

print("voice_id:", voice_id)
print("音色信息已保存到:", output_dir / "voice_info.json")