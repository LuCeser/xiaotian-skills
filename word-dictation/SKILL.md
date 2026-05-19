---
name: dictation
description: 英语和语文默写/听写练习操作指南，使用 vocab_manager.py 和 FSRS 管理词库、到期复习、音频缓存、批改评分、统计查询和语文课文词语。Use when the user says or implies "默写英语", "听写", "录单词", "录入语文词语", "单词复习", "背单词", "再来10个/15个", 报默写结果需要评分, 或询问学习进度/薄弱项。
---

# 默写练习工具

## 目录

- 配置与路径
- 快速决策
- 默写取词流程
- 批改和 review
- 录入词语
- 常用查询和管理
- 学习状态查询
- 个性化和节奏

## 配置与路径

默认从 skill 目录运行命令：

```bash
python3 scripts/vocab_manager.py stats --category english
```

脚本启动时会自动读取本地 `.env`（如果存在），本机私有路径和凭据入口可以放在那里；`.env` 不应发布。

可用环境变量：

- `DICTATION_DATA_DIR`：数据目录，默认 `./data`。
- `DICTATION_DB_PATH`：FSRS SQLite 数据库路径，默认 `$DICTATION_DATA_DIR/vocab.db`。
- `DICTATION_CACHE_DIR`：音频片段缓存目录，默认 `$DICTATION_DATA_DIR/cache/audio`。
- `DICTATION_MANIFEST_DIR`：旧预生成 manifest 目录，默认 `$DICTATION_DATA_DIR/cache`。
- `DICTATION_PYTHON`：旧预生成入口调用 `vocab_manager.py` 时使用的 Python，默认当前解释器。
- `DICTATION_ENV_FILE`：可选 `.env` 文件路径，用于 TTS 凭据。
- `DICTATION_ENGLISH_PROFILE` / `DICTATION_CHINESE_PROFILE`：可选的个性化学习记录文件路径。

TTS 凭据通过环境变量提供：

- `VOLCENGINE_TTS_API_KEY`，或
- `VOLCENGINE_TTS_APP_ID` + `VOLCENGINE_TTS_ACCESS_KEY`

需要临时库或备份库时，用全局 `--db` 覆盖。

## 快速决策

- 用户要录入词语：整理清单，调用 `add`，录完用 `list` 验证。
- 用户说"再来 X 个"：再调 `due --limit X` 取新的到期词。
- 用户报所有结果：按本次会话累计词表一次性 `review`，不要分批提交。
- 用户问进度/薄弱项：用 `stats` + `export` 的实时数据；个性化文件只作补充。

### 两种默写模式，不要混用

| 模式 | 用户说法 | 取词命令 | 说明 |
|------|----------|----------|------|
| **到期复习**（默认） | "默写一下""听写""复习" | `due --limit N --category ...` | FSRS 到期词，已掌握的词不会重复出现。 |
| **完整单元默写** | "完整的词语""全部词语""第X课所有词""课本上的词" | `list --category ... --unit "L..."` | 取出该 unit 全部词，无视 FSRS 状态，用于单元总复习。 |

判断依据：用户明确说"完整的""全部""所有""整课""课本上""给你录的""给我默的"时，走 `list --unit`。

**完整单元默写流程不走 `due`——用户要的是某一课的全部词，不是到期的那一部分。**如果误走 `due`，会只抽出到期词，数量和内容都不对。

## 默写取词流程

先读对应个性化文件（如果已配置）确认默认数量；再判断科目和每段词数：

- 英语：`--category english`，默认每批 15 个，每段 5 个。
- 语文：`--category chinese`，默认每批 15 个，每段 5 个；有范围时优先按课文 unit 过滤。
- 用户明确指定数量时，以用户数量为准；否则以个性化设置为准。

### 模式 A：到期复习（默认）

选词永远通过 `due` 获取到期词语。`due` 是 FSRS 状态的唯一真实来源，保证不会取出已 review 过的词、不会重复出词。不要用缓存 manifest 的词表来选词。

音频缓存只用于避免对同一个词重复调用 TTS。每个词的音频片段缓存在 `cache/audio/{voice_id}/words/{speech_rate}/` 下（永久缓存）。拿到 `due` 返回的词语列表后，逐个检查对应音频片段是否存在，有则复用，没有则现场生成。

#### 1. 取词

```bash
# 不指定范围
python3 scripts/vocab_manager.py due --limit 15 --category chinese

# 指定课次范围
python3 scripts/vocab_manager.py due --limit 15 --category chinese --units "L10纸的发明,L11赵州桥"
```

自然语言课次范围要先查语文个性化文件映射 unit。例如"第2课到第4课"应转换成 `--units "L2燕子,L3荷花,L4昆虫备忘录"`，不要只拼 `L2,L3,L4`。

规则：

- 必须用 FSRS `due` 取词；不要随机抽词，不要从缓存 manifest 读词。
- `due` 会在 `BEGIN IMMEDIATE` 事务里给取出的词设置 `fetch_locked_until = now + 24h`，24 小时内不会再次取出。
- `due` 返回不够数量时，有多少出多少；返回空时告诉用户到期内容都默写完了。
- 只在调试/查看时用 `--peek`，它不会加锁。
- `--exclude` 只是双保险；去重主要依赖 fetch lock。

### 模式 B：完整单元默写

当用户明确要求"某课全部词语""完整词语"时，用 `list --unit` 拿出该单元所有词，然后直接生成音频。这类默写不走 FSRS `due`。

```bash
python3 scripts/vocab_manager.py list --category chinese --unit "L16宇宙的另一边"
```

#### 词库数量核对（关键）

拿到 `list --unit` 的词表后，**先报数量给用户确认**。语文课本词语数通常 20–30 个，如果数量明显不符，要核对：

- **词库多录了**：用户确认课本没有的词（如"楼梯"），用 `delete-words --confirm` 删除。
- **词库漏录了**：用户说课本有但词库没有的词，用 `add` 补录进对应 unit。
- **跨课重复词**：同一个词可能出现在多课课本中，但词库里只能归属一个 unit。完整单元默写时，**按用户指定的课本范围来**，不完全受限于词库 unit 归属。若用户指定的课包含了一个已归在其他 unit 的词（如"希望"归在 L20，但 L17 课本也有它），手动把它加进词单即可，不需要在词库里重复录入。

确认数量一致、词单无误后，再生成音频。

#### 单词数与分段

- `pregenerate_dictation.py` 的 `MAX_INTROS = 30`，意味着一次最多生成 30 个词的音频。超过 30 词时会报 `ValueError: Dictation generation supports up to 30 words`。
- 超过 30 词必须**分多次调用** `generate_dictation_audio()`，每批不超过 30 个词。建议按课拆分（一课一批），避免混乱。
- 语文单课词语通常在 20–30 个，大多数情况下一次可以完成。

### 2. 音频生成：查片段缓存 -> 缺的现场生成 -> ffmpeg 拼接

拿到词表（无论是 `due` 返回还是 `list --unit` 返回）后，调用 `pregenerate_dictation.py` 里的 `generate_dictation_audio()` 函数生成音频。该函数已实现逐片段缓存逻辑：每个词先检查 `words/{speech_rate}/` 下是否已有音频，有则跳过 TTS 调用，没有才生成。

```python
import datetime
import importlib.util
from pathlib import Path

path = Path("scripts/pregenerate_dictation.py").resolve()
spec = importlib.util.spec_from_file_location("pregenerate_dictation", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

words = ["需要", "日本", "阿拉伯"]  # 这里填 due 或 list 返回的词表
config = dict(mod.CHINESE_CONFIG)  # 英语用 dict(mod.ENGLISH_CONFIG)
config["words_per_segment"] = 5

prefix = f"chn_{datetime.datetime.now().strftime('%H%M%S%f')}"  # 英语用 eng_...
audio_files = mod.generate_dictation_audio(
    words,
    config,
    prefix,
    "chinese",  # 英语改为 "english"
)

for p in audio_files:
    print(f"MEDIA:{p}")
```

### 3. 发送音频

- 发送格式必须是 `MEDIA:/absolute/path/to/audio.mp3`。
- 发送后核对"应发送段数 = ceil(词数 / 每段词数)"和实际发送条数一致。
- **微信渠道容易丢语音消息**：连续发送超过4条语音时，后面的可能收不到。建议用户要求一次性全发时，把 `words_per_segment` 调大（如10-15），减少总段数。如果已经分段发出且用户反馈缺段，用更大的段重新合并生成。
- 如果用户说缺了某段，单独重发那一段。
- 默认不要告诉用户每段包含哪些词。只有用户明确要求排查缺段时，才核对本轮实际发送的分段词表后说明。

现场 TTS、音色、ffmpeg 拼接、缓存排查或维护预生成脚本时，先读 [references/tts-cache.md](references/tts-cache.md)。

## 批改和 review

等待用户把本轮所有结果一次性发来后再提交。英语先要 15 个、又“再来 15 个”、最后报 30 个结果时，只做一次包含 30 个词的 `review`。

评分映射：

- 完全正确：`good`
- 漏/多一个字母、大小写错误、错一个字母、小瑕疵：`hard`
- 拼写错误很多或完全不会：`again`
- 照片中字迹不确定时先问用户确认；不要把疑似错误直接判错。

英语 review：

```bash
python3 scripts/vocab_manager.py review --results '{"apple":"good","banana":"hard"}'
```

语文 review 必须带 category，避免中英文同词面误命中：

```bash
python3 scripts/vocab_manager.py review --category chinese --results '{"乌黑":"good","活泼":"again"}'
```

提交后用口语化中文反馈已掌握和近期需要加强的词。对学生保持宽容语气，不输出“你错了”这类表述。

## 录入词语

英语：

```bash
python3 scripts/vocab_manager.py add \
  --unit "Unit 3" \
  --words '{"apple":"苹果","banana":"香蕉"}'
```

带例句：

```bash
python3 scripts/vocab_manager.py add \
  --unit "Unit 3" \
  --words '[{"word":"apple","meaning":"苹果","example":"I like apples."}]'
```

从文件录入：

```bash
python3 scripts/vocab_manager.py add --unit "Unit 3" --file /path/to/words.json
```

语文：

```bash
python3 scripts/vocab_manager.py add \
  --unit "L2燕子" --category chinese \
  --words '{"乌黑":"","活泼":"","春日":""}'
```

语文录入规则：

- Unit 命名建议用 `L{课号}{课名}`，如 `L2燕子`、`L10纸的发明`；不要只写 `L2`。
- 不要依赖照片识别语文词语；黄色高亮词识别率低。让用户报词，有疑问就确认。
- 录入前用 `list --category chinese --unit "L2燕子"` 查重；历史 unit 不一致时用 `rename-unit` 统一。
- 录入后必须 `list --unit` 验证该课全部词语，和用户报的清单核对数量。
- 词语变体以用户当次报的完整组合词为准；被完整组合词包含的短词可删除，独立短词保留。

`add` 会跳过已存在词语。新录入词默认立即 due，state 为 Learning。

## 常用查询和管理

统计：

```bash
python3 scripts/vocab_manager.py stats --category english
python3 scripts/vocab_manager.py stats --category chinese
```

`stats` 字段：

- `due_for_review`：FSRS 判断到期的总数。
- `due_available`：到期且未被锁定、实际可取出的数量。
- `fetch_locked`：当前被锁定的词语总数。
- `due_locked`：到期但被锁定的词语数。

列表和导出：

```bash
python3 scripts/vocab_manager.py list --category chinese --unit "L2燕子"
python3 scripts/vocab_manager.py export --category english
```

`export` 默认只导出 english；语文必须加 `--category chinese`。`export` 会包含 `fetch_locked_until`，可用于排查某个词为什么暂时不出。

管理命令：

```bash
# 重命名 unit
python3 scripts/vocab_manager.py rename-unit --old-unit "L2" --new-unit "L2燕子" --category chinese

# 删除词语：先 dry-run，确认后加 --confirm
python3 scripts/vocab_manager.py delete-words --unit "L99测试" --category chinese
python3 scripts/vocab_manager.py delete-words --unit "L99测试" --category chinese --confirm
python3 scripts/vocab_manager.py delete-words --words "词1,词2,词3" --category chinese --confirm

# 合并 unit
python3 scripts/vocab_manager.py merge-units --target "L2燕子" --sources "L2,L2燕子旧" --category chinese
```

## 学习状态查询

用户问“有什么薄弱项”“学得怎么样”时，用 FSRS 实时数据：

1. 运行 `stats --category english` 或 `stats --category chinese` 看总量、到期、锁定情况。
2. 运行 `export --category ...` 获取每个词的 `difficulty`、`stability`、`state`、`reviews`。
3. 按 `difficulty` 排序，只分析 `reviews > 0` 的词。
4. 汇报高难度词（`difficulty > 5`）、Relearning 词、已掌握词（`difficulty < 3` 且 `stability > 15`）、未开始词（`reviews = 0`）。
5. 有新发现时，可更新对应个性化文件的易错记录或当前状态。

注意：`export --category chinese` 的 JSON 可能含控制字符，解析时用 `json.loads(..., strict=False)` 或先做管道清理。回复用户时用中文自然语言，不要输出 JSON 表格。

## 个性化和节奏

- 默写前可先读对应个性化文件，了解词库进度、易错记录和个性化设置。
- 复习节奏以第二天再复习为主；不要同一天反复安排已经 review 的词。
- FSRS 参数已按小学生调优：`desired_retention=0.85`、`learning_steps=1m/10m`、`relearning_steps=5m`、`maximum_interval=180d`、`enable_fuzzing=False`。
- 新卡 `stability/difficulty` 为 `None` 时脚本按 0 处理。
