# ElevenLabs TTS Skill

[English](README.md) · **简体中文** · [한국어](README.ko.md) · [日本語](README.ja.md)

用 **Eleven v4 Turbo** 把中文或多语种台词合成为 MP3 或裸 PCM。支持 ElevenLabs 官方直连和 OpenRouter 中转。通过 Skill 配音时，Agent 会按人物关系、说话目的和情绪转折选音，安排重音、停顿和呼吸。直接运行 Python 脚本会原样提交台词。

**音色列表与试听**　[Infinity（19 个，含默认音色 Talia）](references/voices-infinity.md) · [中文公开音色（20 个）](references/voices-chinese.md) · [OpenRouter 预设（21 个）](references/voices-premade.md) · [官方 Voice Library](https://elevenlabs.io/app/voice-library)

**自动增强与示例**　[表演指南与中文成稿](references/performance-guide.md) · [16 类音频标签与表演提示](references/audio-tags.md)

## 快速开始

需要 Python 3.9 或更高版本。脚本只用标准库，无需安装 SDK。以下命令从仓库根目录运行。

### 1. 配置通道

在 [SKILL.md](SKILL.md) 同级创建 `.env`，选择一组凭据填入，也可以设置同名环境变量。真实密钥请勿提交或发给 Agent。

**ElevenLabs 官方直连**　[获取官方 Key](https://elevenlabs.io/app/settings/api-keys)

```dotenv
ELEVENLABS_API_KEY=your-elevenlabs-api-key
```

**OpenRouter 中转**　[获取 OpenRouter Key](https://openrouter.ai/settings/keys)

```dotenv
OPENROUTER_API_KEY=your-openrouter-api-key
# 可选，以下是默认值
OPENROUTER_API_BASE=https://openrouter.ai/api/v1
```

脚本优先使用进程环境。仅当两个 Key 都为空时读取 Skill 根目录下的 `.env`。两套 Key 同时可用时优先官方，用 `--provider openrouter` 显式选中转。指定通道缺少凭据时直接报错。

自定义 `OPENROUTER_API_BASE` 时填写受信任的基础地址，保留版本或代理路径前缀，末尾会追加 `/audio/speech`。进程中的非空地址优先于文件配置。中转会收到文本和 OpenRouter Key，远端服务请使用 HTTPS。官方 Key 只发往 `api.elevenlabs.io`。

### 2. 生成第一段语音

```bash
python3 scripts/elevenlabs-tts.py '你好，今天阳光真好。'
```

默认使用 **Talia**（`OZ0L6eISlOejga3XjDFt`）。成功后终端显示简短状态和系统临时目录中的 MP3 绝对路径。临时文件在脚本退出后保留，长期保存请指定 `--output`。

合成会发送文本并可能计费。Talia 是 Voice Library 中的 Infinity 音色。[官方说明](https://elevenlabs.io/docs/eleven-creative/voices/voice-library)指出免费账号无法通过 API 使用 Voice Library 音色。若官方账号为免费版且已配置 OpenRouter，可在上面的命令中加 `--provider openrouter` 使用 Talia。

## 常用命令

**用 Anna Su 配中文对白**

```bash
python3 scripts/elevenlabs-tts.py '[excited]你终于回来啦！' \
  --voice 9lHjugDhwqoxA5MhX0az --output welcome.mp3
```

**从文件生成普通话旁白**

```bash
python3 scripts/elevenlabs-tts.py --input '旁白 稿件.txt' \
  --voice MI36FIkp9wRP7cpWKPTl --language zh \
  --stability 0.5 --similarity 0.75 --seed 42 \
  --output audio/narration.mp3
```

**通过 OpenRouter 使用预设名**

```bash
python3 scripts/elevenlabs-tts.py 'Welcome back!' \
  --provider openrouter --voice george --output english.mp3
```

**通过官方通道输出裸 PCM**

```bash
python3 scripts/elevenlabs-tts.py '请跟着提示慢慢呼吸。' \
  --provider elevenlabs --voice JBFqnCBsd6RMkjVDRZzb --output audio/guide.pcm
```

## 命令行参数

| 参数 | 默认值 | 用法 |
| --- | --- | --- |
| `content` | 与 `--input` 二选一 | 把整段台词作为一个位置参数，保留已有标签 |
| `--input PATH` | 与 `content` 二选一 | 读取 UTF-8 纯文本，可带 BOM，保留换行 |
| `--voice VOICE` | Talia | 传 Voice ID，OpenRouter 也可用预设名 |
| `--provider` | `auto` | `auto`、`elevenlabs` 或 `openrouter` |
| `--output PATH` | 临时 MP3 | 后缀决定格式，支持 `.mp3`、`.pcm` |
| `--language` | 自动识别 | ISO 639-1 两字母语言代码，如 `zh`、`en` |
| `--stability` | 服务端默认 | 0–1，数值高时声音通常更稳定，低时变化更多 |
| `--similarity` | 服务端默认 | 0–1，映射到 `similarity_boost` |
| `--seed` | 不指定 | 0–4294967295，尽量复现同一组输入的效果，无法保证完全一致 |
| `--help` | — | 查看参数说明 |

若台词以连字符开头，将所有选项放在前面，用 `--` 分隔台词。例如 `python3 scripts/elevenlabs-tts.py --provider openrouter -- '--help 是帮助选项。'`。

两种格式分别为 MP3（44100 Hz，128 kbps）和裸 PCM（24000 Hz，16 位小端单声道，无 WAV 文件头）。相对路径从调用时的工作目录计算，脚本自动创建父目录，遇到同名文件会保留原文件并报错。

标准输出仅包含成功生成的文件绝对路径，便于其他程序读取。状态、错误详情和可用的请求 ID 写入标准错误。退出码 0 表示成功，1 表示合成、配置或文件错误，2 表示参数错误。请求失败不自动重试、切换通道或替换音色。

## 使用 Voice Library 公开音色

1. 在本地音色表中搜索，或从 [Voice Library](https://elevenlabs.io/app/voice-library) 复制 Voice ID。
2. 命令行把 ID 原样传给 `--voice`。表外 ID 同样可用，脚本不查表、不验证名称、不查询在线目录，也不修改 My Voices。
3. 通过 Skill 使用时也可直接给出分享链接。Agent 会提取 `?voiceId=VOICE_ID` 的值，或 `/app/voice-lab/share/OWNER_ID/VOICE_ID` 的最后一段。不要将整个链接传给脚本。

[OpenRouter 官方接入说明](https://openrouter.ai/blog/announcements/elevenlabs-on-openrouter/)支持 21 个预设名及其他公开音色的 ID。旧版 Default 音色有账号限制，[ElevenLabs 已公告](https://elevenlabs.io/docs/help-center/product/voices/my-voices/what-are-default-voices)将于 2026 年 12 月 31 日到期。新项目可优先挑选 Infinity，旧项目请先对比样音。

## 作为 Agent Skill 使用

仓库根目录就是 Skill 目录。将整个仓库放入 Agent 的 Skills 目录并命名为 `elevenlabs-tts`，例如 `~/.codex/skills/elevenlabs-tts/SKILL.md`。保留同级的 `scripts/`、`references/` 和 `agents/`。若安装了独立副本，凭据来自该副本的 `.env` 或 Agent 进程环境。

> 请用 $elevenlabs-tts 配这句对白。她等了很久，见到人回来才放心，嘴上还在埋怨。「你怎么才回来，我还以为你不回来了。算了，快进来吧，外面冷。」

> 请用 $elevenlabs-tts 把旁白.txt 配成温柔的普通话女声，原文直读，输出到 audio/intro.mp3。

> 请用 $elevenlabs-tts 给这段台词标注英文情感标签，只返回文本。

> 请用 $elevenlabs-tts 推荐三款适合纪录片的中文男声，给我已有的试听链接。

### 自动增强如何工作

只提供台词即可。Agent 优先挑选符合角色常态的声音，中文优先考虑中文公开音色。给出听众、人物关系或情境时，Agent 可以进一步区分字面语气和潜台词。例如，上面的对白可在「我还以为」处放软声音，到「算了」前才松一口气。

```text
[trying to sound annoyed, hiding her relief]你怎么才回来……
[voice softening]我还以为你不回来了。
[exhales]算了，[gently]快进来吧，外面冷。
```

| 用户要求 | Agent 处理方式 |
| --- | --- |
| 普通配音 | 保留全部用词、数字、专名和已有标签。按场景加入英文提示，可微调标点和普通英文词的重音大小写。通篇平稳时允许不加标签。 |
| 只允许加标签 | 只插入提示，保留所有原字符，包括标点、空格、换行和大小写。 |
| 原文直读 | 跳过增强，原样提交。已有方括号内容仍可能由模型解释。 |
| 只返回标注稿、查音色或听已有样音 | 返回文本或链接，不调用合成服务。 |

只要标注稿时也可以指定允许改动的范围。比如「只加标签，原标点不动，只返回文本」会保留原文格式，不发起合成。

普通单段配音默认只提交一次。增强由当前 Agent 完成，不另调语言模型。稳定性和相似度默认沿用服务端设置。查看[表演指南](references/performance-guide.md)了解怎样处理日常对白、情绪失控与抒情旁白。直接运行[脚本](scripts/elevenlabs-tts.py)时，请自行传入希望模型使用的最终文本。

## 接口与常见问题

| 通道 | HTTP POST 接口 | 模型 | 单次上限（含标签） |
| --- | --- | --- | --- |
| [ElevenLabs](https://elevenlabs.io/docs/api-reference/text-to-speech/stream) | `/v1/text-to-speech/{voice_id}/stream` | `eleven_v4_turbo` | [100,000 字符](https://elevenlabs.io/docs/changelog/2026/11/23) |
| [OpenRouter](https://openrouter.ai/elevenlabs/eleven-v4-turbo-20260930) | `/api/v1/audio/speech` | `elevenlabs/eleven-v4-turbo` | 10,000 字符 |

2026 年 12 月 15 日使用 Eleven v4 Turbo 实测，官方 HTTP 流式接口用 George 成功生成 MP3 和 PCM。OpenRouter 用 Talia、Anna Su 的公开 ID 和 `george` 预设名均成功，Anna Su 同时验证了 MP3 和 PCM 输出。

- **默认调用返回 402**　实测官方免费账号用 Talia 和 Anna Su 均返回 `paid_plan_required`。两套 Key 同时存在时，默认调用会优先走官方通道。已配置 OpenRouter 时，可在命令后加 `--provider openrouter` 继续使用这些音色。
- **找不到音色或无权限**　核对 ID 大小写、所选通道、套餐和公开音色上架状态。官方直连请使用 ID。自定义中转还需支持 `/audio/speech` 和相应的 ElevenLabs 参数。
- **调整语速**　[OpenRouter 说明](https://openrouter.ai/blog/announcements/elevenlabs-on-openrouter/)指出 v4 Turbo 不支持数值语速。可尝试 `[slowly]` 等节奏提示，无法保证精确倍速。脚本没有模型、音高或音量切换参数。
- **长文超限**　按自然段分文件提交，沿用同一 Voice ID。脚本不自动拆分。
- **文件已存在**　换一个输出文件名，或省略 `--output` 生成新的临时文件。

运行离线测试无需 Key。

```bash
python3 -m unittest discover -s tests
```
