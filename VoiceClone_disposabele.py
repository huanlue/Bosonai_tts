import os
from datetime import datetime
from pathlib import Path

import requests

api_key = os.environ.get("BOSON_API_KEY", "").strip()
if not api_key:
    raise RuntimeError("请先设置 BOSON_API_KEY")

reference_audio = Path(
    r"C:\Users\20624\PycharmProjects\Draft\Bosonai_tts"
    r"\arknight_voice\amiya_03\CN_003.wav"
)

reference_text = (
    "私の指輪が変わったように見える…ですか?やっぱりドクターには"
    "ごまかせませんね。そうです、ひとつはこの前壊れてしまいましたから。"
    "でも大丈夫ですよ、もうケルシー先生に新しいものに変えてもらいました。"
    "え?あの時倒れたのと関係してるか…ですか?ドクター、それは"
)

# 这里是真正需要合成的文本，不是参考音频路径。
input_text = "ドクター、今日の作戦計画はもう準備できています。"

with reference_audio.open("rb") as audio_file:
    response = requests.post(
        "https://api.boson.ai/v1/audio/speech",
        headers={"Authorization": f"Bearer {api_key}"},
        files={
            "ref_audio": (
                reference_audio.name,
                audio_file,
                "audio/wav",
            )
        },
        data={
            "model": "higgs-tts-3.1",
            "input": input_text,
            "ref_text": reference_text,
            "language": "jpn",
            "normalize": "true",
            "response_format": "mp3",
        },
        timeout=(10, 180),
    )

print("HTTP:", response.status_code)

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