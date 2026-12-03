# Boson Higgs TTS `input` 高级写作指南

本文面向已经完成 Boson TTS 基础调用、希望进一步提升角色感、情绪表现和语调控制的场景。适用于单次文本转语音和已保存的自定义音色，不涉及 Higgs Realtime 或数字人。

> 注意：`input` 位于 JSON 请求体或 multipart 表单字段中，不是 HTTP 请求头。请求头中需要携带的是 `Authorization: Bearer ...` 和对应的 `Content-Type`。

## 1. 基本信息

接口：

```text
POST https://api.boson.ai/v1/audio/speech
```

模型：

```text
higgs-tts-3.1
higgs-tts-3
```

推荐优先使用 `higgs-tts-3.1`。它支持更多语言、全部预设音色，以及更完整的声音效果控制。

`input` 的规则：

- 普通请求最多 5,000 个字符。
- `stream: true` 时最多 50,000 个字符。
- 控制标签不计入字符上限。
- 除标签外，至少需要一个字母或数字。
- 只接受 Boson 文档中列出的 `<|...|>` 标签。
- 未识别的标签会返回 `400 invalid_field_value`，不会作为普通文字朗读。

## 2. 最小请求

```python
import os
import requests

api_key = os.environ["BOSON_API_KEY"].strip()

response = requests.post(
    "https://api.boson.ai/v1/audio/speech",
    headers={"Authorization": f"Bearer {api_key}"},
    json={
        "model": "higgs-tts-3.1",
        "input": "ドクター、今日の作戦計画はもう準備できています。",
        "voice": "voice_xxxxxxxx",
        "language": "jpn",
        "normalize": True,
        "response_format": "mp3",
    },
    timeout=(10, 180),
)

if not response.ok:
    print(response.status_code, response.text)
    response.raise_for_status()

with open("advanced_tts.mp3", "wb") as f:
    f.write(response.content)
```

其中：

- `voice` 可以是预设音色、自定义 `voice_id`，或 `default`。
- 使用 `voice` 时，不要再同时显式传入 `ref_audio` 和 `ref_text`。
- 自定义音色建议先通过 `POST /v1/audio/voices` 创建，后续复用 `voice_id`。

## 3. `input` 的控制结构

高级写法由三部分组成：

```text
[传递方式标签] + 正文 + [位置标签] + 正文
```

示例：

```text
<|emotion:contemplation|><|prosody:speed_slow|><|prosody:pitch_low|>我一直记得那天的雨。<|prosody:pause|>你真的来过吗？
```

两类标签的行为不同：

### 传递方式标签

控制后续文字的交付方式：

- 情绪 `emotion`
- 风格 `style`
- 语速 `speed`
- 音高 `pitch`
- 表现力 `expressiveness`

这类标签通常放在一句话或一个段落的开头。

### 位置标签

只在放入的位置产生效果：

- 短停顿 `<|prosody:pause|>`
- 长停顿 `<|prosody:long_pause|>`
- 音效 `<|sfx:...|>`

## 4. 标签组替换规则

传递方式标签按“组”生效。新的一组标签会完全替换上一组，而不是逐项叠加。

```text
<|emotion:sadness|><|prosody:speed_slow|>第一句。<|emotion:determination|>第二句。
```

上面第二句只有 `determination`，速度会恢复默认；它不是“坚定但缓慢”。

如果第二句仍需要慢速，应重复速度标签：

```text
<|emotion:sadness|><|prosody:speed_slow|>第一句。<|emotion:determination|><|prosody:speed_slow|>第二句。
```

想彻底回到中性交付：

```text
<|reset|>
```

## 5. Emotion：情绪控制

### 常用情绪

| 标签 | 情绪 |
|---|---|
| `<|emotion:elation|>` | 兴高采烈 |
| `<|emotion:amusement|>` | 觉得有趣、带笑 |
| `<|emotion:enthusiasm|>` | 热情、兴奋 |
| `<|emotion:determination|>` | 坚定、果断 |
| `<|emotion:pride|>` | 自豪 |
| `<|emotion:contentment|>` | 平静满足 |
| `<|emotion:affection|>` | 温柔、亲切 |
| `<|emotion:relief|>` | 松了一口气 |
| `<|emotion:contemplation|>` | 思考、内省 |
| `<|emotion:confusion|>` | 困惑 |
| `<|emotion:surprise|>` | 惊讶 |
| `<|emotion:awe|>` | 惊叹 |
| `<|emotion:longing|>` | 思念、渴望 |
| `<|emotion:arousal|>` | 强烈的情感唤起 |
| `<|emotion:anger|>` | 愤怒 |
| `<|emotion:fear|>` | 恐惧 |
| `<|emotion:disgust|>` | 厌恶 |
| `<|emotion:bitterness|>` | 苦涩、怨气 |
| `<|emotion:sadness|>` | 悲伤 |
| `<|emotion:shame|>` | 羞耻 |
| `<|emotion:helplessness|>` | 无力感 |

### 写法建议

- 一段话只建立一到两种主导情绪，避免同时堆叠多个互相冲突的情绪。
- 情绪切换应跟随台词内容，而不是每句话都换一次。
- 可以用标点和停顿强化情绪，但没有必要把所有情绪都写成“强烈”。
- 角色对白通常更适合“克制但可辨识”的情绪，不要默认把情绪拉满。

角色独白示例：

```text
<|emotion:contemplation|><|prosody:speed_slow|><|prosody:expressive_low|>原来如此。<|prosody:pause|>这就是你一直没有告诉我的事情。
```

情绪转折示例：

```text
<|emotion:confusion|>可是，我明明把文件放在这里了。<|prosody:pause|><|emotion:determination|><|prosody:speed_slow|>算了。现在不是追究这些的时候。
```

## 6. Style：整体交付风格

| 标签 | 效果 |
|---|---|
| `<|style:singing|>` | 歌唱 |
| `<|style:shouting|>` | 呼喊、提高投射感 |
| `<|style:whispering|>` | 耳语 |

示例：

```text
<|style:whispering|><|prosody:speed_slow|>博士，别出声。<|prosody:pause|>走廊里有人。
```

`shouting` 和 `whispering` 会明显改变发声方式，适合关键句，不建议整篇持续使用。

## 7. Prosody：语速、音高、停顿和表现力

### 语速

| 标签 | 近似速度 |
|---|---|
| `<|prosody:speed_very_slow|>` | 约 0.65 倍 |
| `<|prosody:speed_slow|>` | 约 0.85 倍 |
| 默认 | 约 1 倍 |
| `<|prosody:speed_fast|>` | 约 1.2 倍 |
| `<|prosody:speed_very_fast|>` | 约 1.4 倍 |

### 音高

| 标签 | 近似效果 |
|---|---|
| `<|prosody:pitch_low|>` | 约降低 3 个半音 |
| `<|prosody:pitch_high|>` | 约升高 2.5 个半音 |

音高标签改变的是基础音高，不等同于情绪。不要为了表现坚定就机械升调，也不要为了悲伤就机械降调。

### 停顿

| 标签 | 近似时长 |
|---|---|
| `<|prosody:pause|>` | 约 400–700 ms |
| `<|prosody:long_pause|>` | 约 700–1500 ms |

停顿应放在真正发生语义停顿的位置：

```text
答案很简单。<|prosody:pause|>但你未必愿意接受。
```

### 表现力

| 标签 | 效果 |
|---|---|
| `<|prosody:expressive_high|>` | 更丰富的口气和起伏 |
| `<|prosody:expressive_low|>` | 更平直、克制 |

```text
<|emotion:sadness|><|prosody:speed_slow|><|prosody:expressive_low|>没事。我早就习惯了。
```

## 8. Sound Effects：声音效果

Higgs TTS 3.1 支持：

```text
<|sfx:cough|>
<|sfx:laughter|>
<|sfx:crying|>
<|sfx:screaming|>
<|sfx:burping|>
<|sfx:humming|>
<|sfx:sigh|>
<|sfx:sniff|>
<|sfx:sneeze|>
```

这些声音由当前说话音色发出，不是外部混音素材。

Higgs TTS 3.1：

```text
抱歉，让我缓一下。<|sfx:cough|>我们继续。
```

Higgs TTS 3：

```text
抱歉，让我缓一下。<|sfx:cough|>咳，我们继续。
```

Higgs TTS 3 需要给声音效果补一个实际文字提示，3.1 可以只用标签。

## 9. 个性化语音的推荐结构

### 结构一：稳定角色声线

```text
<|emotion:contentment|><|prosody:speed_slow|><|prosody:expressive_low|>今天的情报不多。<|prosody:pause|>但每一份都值得仔细看。
```

适合：冷静、可靠、日常对话。

### 结构二：先轻声，后坚定

```text
<|style:whispering|><|prosody:speed_slow|>我明白了。<|prosody:pause|><|emotion:determination|><|prosody:speed_slow|>这件事交给我。
```

注意第二组标签替换了第一组，所以耳语不会延续到第二句。

### 结构三：思考中停顿

```text
<|emotion:contemplation|><|prosody:speed_slow|>如果源石结晶的扩散速度保持不变……<|prosody:long_pause|>那么，我们还有不到十二小时。
```

### 结构四：温柔关心

```text
<|emotion:affection|><|prosody:speed_slow|><|prosody:pitch_low|><|prosody:expressive_low|>博士，今天就到这里吧。<|prosody:pause|>剩下的工作，我明天会处理。
```

### 结构五：克制的悲伤

```text
<|emotion:sadness|><|prosody:speed_slow|><|prosody:expressive_low|>我记得每一个名字。<|prosody:long_pause|>只是有些名字，我再也没能叫出口。
```

### 结构六：惊喜转折

```text
<|emotion:surprise|><|prosody:speed_fast|>等等，这是……<|prosody:pause|><|emotion:elation|><|prosody:speed_fast|>你真的把它带回来了！
```

## 10. 多语言和口音

`language` 使用 ISO 639-3 三字母代码，主要用于数字、日期、货币和缩写的文本规范化。

| 语言 | 代码 |
|---|---|
| 中文普通话 | `cmn` |
| 中文兼容代码 | `zho` |
| 粤语 | `yue` |
| 英语 | `eng` |
| 美式英语 | `eng` |
| 日语 | `jpn` |
| 韩语 | `kor` |
| 希腊语 | `ell` |

不要使用 `zh`、`en`、`ja`、`ko`、`el` 或 `en-US`。

口音不由 `language` 字段决定：

- 美式英语需要美式英语预设音色或参考音频。
- 英式英语需要英式英语预设音色或参考音频。
- 克隆音色时，待合成文本最好与参考音频使用相同语言和口音。

日文示例：

```python
"input": "ドクター、今日の作戦計画はもう準備できています。",
"language": "jpn"
```

希腊语示例：

```python
"input": "Η συνάντηση είναι στις 3 Μαρτίου.",
"language": "ell"
```

多语言混排时，如果包含日期、金额或缩写，建议按语言拆成多个请求，避免规范化语言只能覆盖其中一部分。

## 11. Pronunciation Dictionary：专有名词读法

对角色名、品牌名和缩写，可以使用发音词典：

```python
payload = {
    "model": "higgs-tts-3.1",
    "input": "Amiya 向 Doctor 汇报了最新情况。",
    "voice": "voice_xxxxxxxx",
    "language": "eng",
    "pronunciation_dictionary": [
        {
            "text": "Amiya",
            "pronunciation": "ah MEE yah",
        },
        {
            "text": "Doctor",
            "pronunciation": "DAHK ter",
            "case_sensitive": True,
        },
    ],
}
```

规则：

- 最多 1,000 条。
- `text` 和 `pronunciation` 各 1–64 个字符。
- `pronunciation` 只支持字母、空格、撇号、连字符和中点。
- 数字和符号应先写成词语。
- 默认不区分大小写，设置 `case_sensitive: true` 后才严格匹配。
- 词典中匹配到的内容不会再被文本规范化改写。

## 12. 文本规范化和数字读法

保持：

```python
"normalize": True
```

模型会把数字、日期、时间、金额、单位、网址、邮箱、电话号码、缩写和符号展开成适合朗读的形式。

例如：

```text
Your appointment is on Thu, Mar 3rd at 8:05 AM.
```

设置正确的 `language` 可以获得更稳定的规范化结果。语言代码有效但填错时，请求可能成功，但数字和日期会按错误语言读取。

## 13. 长文本和分段

普通非流式请求建议每段控制在 5,000 字符以内。长内容应优先按语义拆段：

- 每个说话轮次一段。
- 每个情绪转折点一段。
- 每个场景或章节一段。
- 每个独立音效用单独的短段。

分段还便于：

- 单独重生成效果不佳的句子。
- 为不同段落使用不同情绪和语速。
- 后续拼接时保持统一音色。

## 14. 推荐组合模板

### 温柔陈述

```text
<|emotion:affection|><|prosody:speed_slow|><|prosody:expressive_low|>正文
```

### 冷静分析

```text
<|emotion:contemplation|><|prosody:speed_slow|><|prosody:expressive_low|>正文
```

### 坚定命令

```text
<|emotion:determination|><|prosody:speed_fast|><|prosody:expressive_high|>正文
```

### 轻声提醒

```text
<|style:whispering|><|prosody:speed_slow|><|prosody:expressive_low|>正文
```

### 真切关怀

```text
<|emotion:affection|><|prosody:speed_slow|><|prosody:pitch_low|>正文
```

### 惊愕

```text
<|emotion:surprise|><|prosody:speed_fast|><|prosody:expressive_high|>正文
```

## 15. 不推荐的写法

### 不要使用 SSML

以下写法不受支持：

```text
<prosody rate="0.9" pitch="-2st">正文</prosody>
```

应使用：

```text
<|prosody:speed_slow|><|prosody:pitch_low|>正文
```

### 不要依赖 OpenAI 的 `speed` 或 `instructions`

```python
{
    "speed": 0.9,
    "instructions": "用温柔的语气朗读"
}
```

Boson 不支持通过这两个字段控制 Higgs TTS 的交付方式。应把控制标签写入 `input`。

### 不要堆叠未知标签

```text
<|emotion:sad_but_brave|>
```

该标签不在官方列表中，会返回 `400`。要表达“悲伤但坚定”，可以拆成两个短段：

```text
<|emotion:sadness|><|prosody:speed_slow|>我确实很难过。<|prosody:pause|><|emotion:determination|><|prosody:speed_slow|>但我不会停在这里。
```

### 不要在标签组之间遗漏需要延续的控制

新标签组整体替换旧标签组。情绪变化后如需继续慢速，应再次写 `<|prosody:speed_slow|>`。

## 16. 错误排查

| 错误 | 常见原因 |
|---|---|
| `400 invalid_field_value` | 控制标签拼错、语言代码错误、字段值不合法 |
| `401 Unauthorized` | API Key 缺失、失效或没有通过 Bearer 发送 |
| `403` | 无权使用该自定义音色，或账号配额限制 |
| `404 voice_not_found` | `voice_id` 不存在、已删除或属于其他账号 |
| `429 insufficient_quota` | 账号额度不足，重试无法解决 |
| 生成内容在朗读标签名 | 使用了不存在的标签格式或 SSML |
| 克隆效果差 | 参考音频有噪声、多人声、`ref_text` 不准确或语言不匹配 |

调试时建议保留：

- 实际发送的 `input`
- `model`
- `voice_id`
- `language`
- 响应状态码
- 服务端返回的 `error.message`

不要打印或提交完整 API Key。

## 17. 最终检查清单

- `input` 是待朗读正文，不是 WAV 文件路径。
- 使用自定义音色时，`voice_id` 与目标角色正确对应。
- `ref_text` 与实际参考音频逐字一致。
- `language` 使用 ISO 639-3 三字母代码。
- 只在标签组开头放置传递方式标签。
- 情绪切换后重复仍需保留的速度、音高和表现力标签。
- 停顿和音效放在正确语义位置。
- 不使用 SSML、`speed`、`instructions` 或未知标签。
- 长文本按场景、情绪和说话轮次拆段。
- 先生成短句验证音色和标签效果，再批量处理长文本。

## 18. 参考

- Create a speech: https://docs.boson.ai/api-reference/audio/create-a-speech
- Higgs TTS tags: https://docs.boson.ai/models/higgs-tts/tags
- Languages: https://docs.boson.ai/models/higgs-tts/languages
- Voices: https://docs.boson.ai/models/higgs-tts/voices
- OpenAI migration notes: https://docs.boson.ai/models/higgs-tts/openai-compatible
