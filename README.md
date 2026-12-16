# ElevenLabs TTS Skill

**English** · [简体中文](README.zh-CN.md) · [한국어](README.ko.md) · [日本語](README.ja.md)

Synthesize Chinese or multilingual scripts into MP3 or raw PCM using **Eleven v4 Turbo**. Supports both direct ElevenLabs API calls and OpenRouter routing. When invoked as a Skill, the agent chooses voices based on character relationships, speaking intent, and emotional turns, and directs emphasis, pauses, and breathing. Running the Python script directly submits the text verbatim.

**Voices & Previews:** [Infinity (19 voices, including default Talia)](references/voices-infinity.md) · [Chinese Public Voices (20)](references/voices-chinese.md) · [OpenRouter Presets (21)](references/voices-premade.md) · [Official Voice Library](https://elevenlabs.io/app/voice-library)

**Auto-Enhancement & Examples:** [Performance Guide & Chinese Script Examples](references/performance-guide.md) · [16 Audio Tag Categories & Performance Cues](references/audio-tags.md)

## Quick Start

Requires Python 3.9 or higher. The script uses only the Python standard library—no SDK installation required. Run the commands below from the repository root.

### 1. Configure a Provider

Create a `.env` file alongside [SKILL.md](SKILL.md) with one set of credentials, or export the same environment variables. Never commit real keys or share them with an agent.

**ElevenLabs Direct** — [Get an ElevenLabs API Key](https://elevenlabs.io/app/settings/api-keys)

```dotenv
ELEVENLABS_API_KEY=your-elevenlabs-api-key
```

**OpenRouter** — [Get an OpenRouter API Key](https://openrouter.ai/settings/keys)

```dotenv
OPENROUTER_API_KEY=your-openrouter-api-key
# Optional; default value shown below
OPENROUTER_API_BASE=https://openrouter.ai/api/v1
```

The script checks process environment variables first and reads `.env` in the Skill root only when both keys are unset. When both keys are available, ElevenLabs direct is preferred by default; pass `--provider openrouter` to explicitly select OpenRouter. Specifying a provider without its credentials fails immediately.

When setting a custom `OPENROUTER_API_BASE`, provide a trusted base URL and keep any version or proxy path prefix; `/audio/speech` is appended automatically. A non-empty process environment value overrides the `.env` file. The relay receives both your text and your OpenRouter key—use HTTPS for remote endpoints. Your ElevenLabs key is only sent to `api.elevenlabs.io`.

### 2. Generate Your First Clip

```bash
python3 scripts/elevenlabs-tts.py 'Hello, the sunshine feels wonderful today.'
```

Uses **Talia** (`OZ0L6eISlOejga3XjDFt`) by default. On success, the terminal prints a brief status line and the absolute path to the MP3 in your system temporary directory. Temporary files remain after the script exits; specify `--output` to save to a permanent path.

Synthesis sends your text to the provider and may incur charges. Talia is an Infinity voice in the Voice Library. According to the [official documentation](https://elevenlabs.io/docs/eleven-creative/voices/voice-library), free accounts cannot use Voice Library voices via the API. If your ElevenLabs account is on the free plan and you have OpenRouter configured, add `--provider openrouter` to the command above to use Talia.

## Common Commands

**Chinese dialogue with Anna Su**

```bash
python3 scripts/elevenlabs-tts.py '[excited]你终于回来啦！' \
  --voice 9lHjugDhwqoxA5MhX0az --output welcome.mp3
```

**Mandarin narration from a file**

```bash
python3 scripts/elevenlabs-tts.py --input 'narration script.txt' \
  --voice MI36FIkp9wRP7cpWKPTl --language zh \
  --stability 0.5 --similarity 0.75 --seed 42 \
  --output audio/narration.mp3
```

**Preset name via OpenRouter**

```bash
python3 scripts/elevenlabs-tts.py 'Welcome back!' \
  --provider openrouter --voice george --output english.mp3
```

**Raw PCM via ElevenLabs direct**

```bash
python3 scripts/elevenlabs-tts.py 'Please follow the prompts and breathe slowly.' \
  --provider elevenlabs --voice JBFqnCBsd6RMkjVDRZzb --output audio/guide.pcm
```

## Command-Line Arguments

| Argument | Default | Usage |
| --- | --- | --- |
| `content` | Mutually exclusive with `--input` | Pass the entire script as a single positional argument; preserves existing tags |
| `--input PATH` | Mutually exclusive with `content` | Read UTF-8 plain text (BOM supported), preserving line breaks |
| `--voice VOICE` | Talia | Voice ID; OpenRouter also accepts preset names |
| `--provider` | `auto` | `auto`, `elevenlabs`, or `openrouter` |
| `--output PATH` | Temporary MP3 | File extension sets the format: `.mp3` or `.pcm` |
| `--language` | Auto-detect | Two-letter ISO 639-1 language code, such as `zh` or `en` |
| `--stability` | Server default | `0–1`; higher values are generally steadier, lower values add more variation |
| `--similarity` | Server default | `0–1`; maps to `similarity_boost` |
| `--seed` | Unset | `0–4294967295`; best-effort reproducibility for identical inputs, not guaranteed |
| `--help` | — | Show argument help |

If your script starts with a hyphen, place all options first and separate the text with `--`. For example: `python3 scripts/elevenlabs-tts.py --provider openrouter -- '--help shows the help option.'`.

The two supported formats are MP3 (44100 Hz, 128 kbps) and raw PCM (24000 Hz, 16-bit little-endian mono, no WAV header). Relative paths are resolved from the caller's working directory. The script creates parent directories automatically, and if the target file already exists it preserves the existing file and exits with an error.

Standard output contains only the absolute path to the generated file on success, making it easy for other programs to consume. Status messages, error details, and any available request ID are written to standard error. Exit code `0` indicates success, `1` indicates a synthesis, configuration, or file error, and `2` indicates an argument error. Failed requests are not automatically retried, switched to another provider, or given a fallback voice.

## Using Public Voice Library Voices

1. Search the local voice tables, or copy a Voice ID from the [Voice Library](https://elevenlabs.io/app/voice-library).
2. Pass the ID as-is to `--voice` on the command line. IDs not listed in the local tables work as well—the script does not look up tables, validate names, query online catalogs, or modify My Voices.
3. When using the Skill, you can also provide a share link directly. The agent extracts the value of `?voiceId=VOICE_ID`, or the final path segment of `/app/voice-lab/share/OWNER_ID/VOICE_ID`. Do not pass the full URL to the script.

Per the [OpenRouter announcement](https://openrouter.ai/blog/announcements/elevenlabs-on-openrouter/), 21 preset names and other public Voice IDs are supported. Legacy Default voices have account restrictions, and [ElevenLabs has announced](https://elevenlabs.io/docs/help-center/product/voices/my-voices/what-are-default-voices) they will expire on December 31, 2026. Prefer Infinity voices for new projects, and compare audio samples before migrating existing ones.

## Using as an Agent Skill

The repository root is the Skill directory. Place the entire repository into your agent's Skills directory named `elevenlabs-tts`, for example `~/.codex/skills/elevenlabs-tts/SKILL.md`, keeping the sibling `scripts/`, `references/`, and `agents/` directories together. If installed as a standalone copy, credentials come from that copy's `.env` file or the agent's process environment.

> Use $elevenlabs-tts to voice this line. She waited a long time and is relieved they finally made it home, though she's still grumbling on the surface: "Why are you only getting back now? I thought you weren't coming back. Forget it—come inside, it's cold out."

> Use $elevenlabs-tts to narrate narration.txt in a gentle Mandarin female voice, read verbatim, and output to audio/intro.mp3.

> Use $elevenlabs-tts to annotate this script with English emotion tags and return text only.

> Use $elevenlabs-tts to recommend three Chinese male voices suitable for documentaries and share their existing preview links.

### How Auto-Enhancement Works

Providing only the script is enough. The agent prioritizes a voice that fits the character's baseline persona, preferring Chinese public voices for Chinese lines. When given the listener, character relationship, or context, the agent can further distinguish literal phrasing from subtext. For example, the dialogue above can soften on "I thought" before letting out a breath right before "Forget it".

```text
[trying to sound annoyed, hiding her relief] Why are you only getting back now...
[voice softening] I thought you weren't coming back.
[exhales] Forget it, [gently] come inside, it's cold out.
```

| User Request | Agent Behavior |
| --- | --- |
| Normal voicing | Preserves all wording, numbers, proper nouns, and existing tags. Adds English cues based on the scene, and may lightly adjust punctuation and emphasis capitalization on ordinary English words. Tags may be omitted for steady passages. |
| Tags only | Inserts cues only, preserving every original character including punctuation, spaces, line breaks, and casing. |
| Verbatim / read as written | Skips enhancement and submits the text as-is. Existing bracketed text may still be interpreted by the model. |
| Annotated text only, voice lookup, or listening to existing previews | Returns text or links without calling the synthesis service. |

When requesting an annotated script only, you can also specify the allowed scope of edits. For example, "add tags only, keep original punctuation, return text only" preserves the original formatting without calling the API.

Standard single-passage voicing submits only one request by default. Enhancement is handled by the active agent without invoking a separate language model. Stability and similarity use server defaults unless requested. See the [Performance Guide](references/performance-guide.md) for handling everyday dialogue, emotional outbursts, and lyrical narration. When running the [script](scripts/elevenlabs-tts.py) directly, pass the exact final text you want the model to read.

## Endpoints & Troubleshooting

| Provider | HTTP POST Endpoint | Model | Single-Request Limit (incl. tags) |
| --- | --- | --- | --- |
| [ElevenLabs](https://elevenlabs.io/docs/api-reference/text-to-speech/stream) | `/v1/text-to-speech/{voice_id}/stream` | `eleven_v4_turbo` | [100,000 characters](https://elevenlabs.io/docs/changelog/2026/11/23) |
| [OpenRouter](https://openrouter.ai/elevenlabs/eleven-v4-turbo-20260930) | `/api/v1/audio/speech` | `elevenlabs/eleven-v4-turbo` | 10,000 characters |

Tested on December 15, 2026 with Eleven v4 Turbo: the direct ElevenLabs HTTP streaming endpoint generated both MP3 and PCM with George. OpenRouter succeeded with public Voice IDs for Talia and Anna Su as well as the `george` preset name, with both MP3 and PCM verified on Anna Su.

- **Default call returns 402** — On a free ElevenLabs account, both Talia and Anna Su returned `paid_plan_required` in testing. When both API keys are present, default calls prefer ElevenLabs direct. If OpenRouter is configured, append `--provider openrouter` to keep using those voices.
- **Voice not found or unauthorized** — Check Voice ID capitalization, the selected provider, your plan tier, and whether the public voice is still listed. Direct ElevenLabs calls require a Voice ID. Custom relays must also support `/audio/speech` and the corresponding ElevenLabs parameters.
- **Adjusting speaking rate** — According to [OpenRouter's guide](https://openrouter.ai/blog/announcements/elevenlabs-on-openrouter/), v4 Turbo does not support numeric speed controls. You can try pacing cues such as `[slowly]`, though an exact speed multiplier is not guaranteed. The script has no flags for switching model, pitch, or volume.
- **Text exceeds character limit** — Split long scripts into separate files along natural paragraphs and reuse the same Voice ID. The script does not auto-split.
- **File already exists** — Choose a different output filename, or omit `--output` to generate a new temporary file.

Offline unit tests require no API keys:

```bash
python3 -m unittest discover -s tests
```
