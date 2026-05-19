# TTS 和音频缓存参考

读取本文件的场景：现场生成默写音频、排查缓存命中/缺失、维护 `pregenerate_dictation.py`、修改音色/模型/语速、处理 TTS 或 ffmpeg 错误。

## 目录

- 运行结构
- 逐片段缓存
- 手动生成音频
- TTS 参数

## 运行结构

- 预生成脚本：`scripts/pregenerate_dictation.py`（仍作为 `generate_dictation_audio()` 函数的载体使用，但不再建议由 cron 定时调用）。
- 旧 cron 定时预生成：已废弃。选词改由 `due` 按需取词，音频片段按需生成+永久缓存，不再预生成整日音频。
- 旧 manifest：已废弃。旧的 `dictation_cache_{date}.json` 文件可忽略。
- 音频输出：mp3。
- 缓存目录：默认 `$DICTATION_DATA_DIR/cache/audio`，可用 `DICTATION_CACHE_DIR` 覆盖。
- 缓存清理：`segments/` 下的拼接文件可定期清理；词语、引导语、静音片段永久缓存。

## 逐片段缓存

缓存目录按音色隔离，并按 speech rate 分层：

```text
$DICTATION_CACHE_DIR/{voice_id}/
  intros/
    -10/
      .cache_meta.json
      number_1.mp3 ... number_30.mp3
  words/
    -30/
      .cache_meta.json
      apple.mp3, 荷花.mp3, ...
  silence/
    silence_500ms.mp3
    silence_800ms.mp3
    silence_1500ms.mp3
  segments/
    eng_20260508_1.mp3
    chn_20260508_1.mp3
    _fallback_20260508_english_word_abc123.mp3
```

每个词的拼接模式：

```text
[引导语] + [0.8s静音] + [单词] + [0.5s静音] + [单词] + [1.5s静音]
```

分层语速：

- 引导语：`speech_rate=-10`，约 0.9x。
- 单词/词语：`speech_rate=-30`，约 0.7x，可按用户反馈调整。

缓存规则：

- `intros/{speech_rate}` 和 `words/{speech_rate}` 永久缓存；新词才调 TTS。
- 每个 speech rate 目录有 `.cache_meta.json`，记录 provider、voice、model、speech_rate；参数变化时自动清空重建。
- `silence/` 由 ffmpeg 生成并永久缓存。
- `segments/` 是拼接结果，可定期清理。
- fallback 到 edge 时写入 `segments/_fallback_*`，不要污染永久缓存。

## 手动生成音频

需要现场生成默写音频时，复用预生成脚本里的 `generate_dictation_audio()`，它会处理永久片段缓存、fallback 隔离和 ffmpeg 拼接。

```python
import datetime
import importlib.util
from pathlib import Path

path = Path("scripts/pregenerate_dictation.py").resolve()
spec = importlib.util.spec_from_file_location("pregenerate_dictation", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

words = ["apple", "banana"]  # 或 ["乌黑", "活泼"]
config = dict(mod.ENGLISH_CONFIG)  # 语文改用 dict(mod.CHINESE_CONFIG)
config["words_per_segment"] = 5
prefix = f"eng_manual_{datetime.datetime.now().strftime('%H%M%S%f')}"  # 语文可用 chn_manual_...

audio_files = mod.generate_dictation_audio(
    words,
    config,
    prefix,
    "english",          # 语文改为 "chinese"
)

for p in audio_files:
    print(f"MEDIA:{p}")
```

不要直接执行整个 `pregenerate_dictation.py`。它仍包含旧的预生成入口逻辑。只 import 其中的 `generate_dictation_audio()` 函数。取词用 `vocab_manager.py due`，音频生成用该函数。

## TTS 参数

| 项目 | 英语 | 语文 |
|---|---|---|
| 主 provider | volcengine | volcengine |
| 主音色 | `saturn_zh_female_qingyingduoduo_cs_tob` | `zh_female_yingyujiaoxue_uranus_bigtts` |
| 兜底 edge 音色 | `en-US-JennyNeural` | `zh-CN-XiaoxiaoNeural` |
| 模型 | `seed-tts-2.0-expressive` | `seed-tts-2.0-expressive` |
| 引导语语速 | `speech_rate=-10` | `speech_rate=-10` |
| 单词/词语语速 | `speech_rate=-30` | `speech_rate=-30` |
| 每段词数 | 默写默认 5 | 5 |
| 输出格式 | mp3 | mp3 |

注意：

- saturn 前缀音色不支持 SSML；`<break>` 和 `<prosody>` 不要用。
- `context_texts`、`silence_duration` 对 saturn 音色实测无效。
- 禁止通过省略号、多余逗号或句号控制语速。
- 停顿必须由 ffmpeg 静音片段控制。
- 切换 provider 只改配置里的 `active` 字段。
- 用户反馈某个词听不清时，可单独重读该词。

静音文件生成方式：

```bash
ffmpeg -y -f lavfi -i anullsrc=r=24000:cl=mono -t {duration} -acodec libmp3lame -q:a 9 {path}
```
