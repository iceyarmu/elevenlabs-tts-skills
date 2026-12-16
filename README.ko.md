# ElevenLabs TTS Skill

[English](README.md) · [简体中文](README.zh-CN.md) · **한국어** · [日本語](README.ja.md)

**Eleven v4 Turbo**를 사용해 중국어 또는 다국어 대사를 MP3나 원본 PCM(raw PCM)으로 합성합니다. ElevenLabs 공식 API 직접 연결과 OpenRouter 경유를 모두 지원합니다. Skill로 더빙할 때 Agent는 인물 관계, 발화 의도, 감정 전환에 맞춰 음성을 선택하고 강세·휴지·호흡을 연출합니다. Python 스크립트를 직접 실행하면 입력 텍스트를 그대로 전송합니다.

**음성 목록 및 미리 듣기:** [Infinity(19개, 기본 음성 Talia 포함)](references/voices-infinity.md) · [중국어 공개 음성(20개)](references/voices-chinese.md) · [OpenRouter 프리셋(21개)](references/voices-premade.md) · [공식 Voice Library](https://elevenlabs.io/app/voice-library)

**자동 보정 및 예시:** [연기 가이드 및 중국어 대본 예시](references/performance-guide.md) · [16개 카테고리 오디오 태그 및 연기 큐](references/audio-tags.md)

## 빠른 시작

Python 3.9 이상이 필요합니다. 스크립트는 표준 라이브러리만 사용하므로 별도의 SDK를 설치할 필요가 없습니다. 아래 명령은 저장소 루트 디렉터리에서 실행하세요.

### 1. 공급자 설정

[SKILL.md](SKILL.md)와 같은 디렉터리에 `.env` 파일을 만들어 인증 정보 한 세트를 입력하거나, 같은 이름의 환경 변수를 설정합니다. 실제 API 키를 커밋하거나 Agent에게 전달하지 마세요.

**ElevenLabs 공식 직접 연결** — [공식 API 키 발급](https://elevenlabs.io/app/settings/api-keys)

```dotenv
ELEVENLABS_API_KEY=your-elevenlabs-api-key
```

**OpenRouter 경유** — [OpenRouter API 키 발급](https://openrouter.ai/settings/keys)

```dotenv
OPENROUTER_API_KEY=your-openrouter-api-key
# 선택 사항이며, 아래는 기본값입니다
OPENROUTER_API_BASE=https://openrouter.ai/api/v1
```

스크립트는 프로세스 환경 변수를 우선 사용하며, 두 키가 모두 비어 있을 때만 Skill 루트 디렉터리의 `.env`를 읽습니다. 두 세트의 키가 모두 있으면 공식 채널을 우선 사용하며, OpenRouter를 명시적으로 쓰려면 `--provider openrouter`를 지정합니다. 지정한 공급자의 키가 없으면 즉시 오류를 반환합니다.

사용자 지정 `OPENROUTER_API_BASE`를 설정할 때는 신뢰할 수 있는 기본 URL을 입력하고 버전 또는 프록시 경로 접두사를 유지하세요. 끝에 `/audio/speech`가 자동으로 붙습니다. 프로세스 환경에 비어 있지 않은 값이 있으면 파일 설정보다 우선합니다. 중계 서버에는 텍스트와 OpenRouter 키가 전송되므로 원격 엔드포인트는 HTTPS를 사용하세요. ElevenLabs 공식 키는 `api.elevenlabs.io`로만 전송됩니다.

### 2. 첫 번째 음성 생성

```bash
python3 scripts/elevenlabs-tts.py '안녕하세요, 오늘 햇살이 정말 좋네요.'
```

기본 음성은 **Talia**(`OZ0L6eISlOejga3XjDFt`)입니다. 성공하면 터미널에 간단한 상태와 시스템 임시 디렉터리에 생성된 MP3 파일의 절대 경로가 출력됩니다. 임시 파일은 스크립트 종료 후에도 유지되며, 영구 저장하려면 `--output`을 지정하세요.

음성 합성은 텍스트를 외부로 전송하며 요금이 발생할 수 있습니다. Talia는 Voice Library의 Infinity 음성입니다. [공식 문서](https://elevenlabs.io/docs/eleven-creative/voices/voice-library)에 따르면 무료 계정은 API를 통해 Voice Library 음성을 사용할 수 없습니다. 공식 계정이 무료 플랜이고 OpenRouter가 설정되어 있다면 위 명령에 `--provider openrouter`를 추가해 Talia를 사용할 수 있습니다.

## 자주 사용하는 명령

**Anna Su로 중국어 대사 생성**

```bash
python3 scripts/elevenlabs-tts.py '[excited]你终于回来啦！' \
  --voice 9lHjugDhwqoxA5MhX0az --output welcome.mp3
```

**파일에서 표준 중국어 내레이션 생성**

```bash
python3 scripts/elevenlabs-tts.py --input '내레이션 원고.txt' \
  --voice MI36FIkp9wRP7cpWKPTl --language zh \
  --stability 0.5 --similarity 0.75 --seed 42 \
  --output audio/narration.mp3
```

**OpenRouter에서 프리셋 이름 사용**

```bash
python3 scripts/elevenlabs-tts.py 'Welcome back!' \
  --provider openrouter --voice george --output english.mp3
```

**공식 채널로 원본 PCM 출력**

```bash
python3 scripts/elevenlabs-tts.py '안내에 따라 천천히 호흡해 주세요.' \
  --provider elevenlabs --voice JBFqnCBsd6RMkjVDRZzb --output audio/guide.pcm
```

## 명령줄 인자

| 인자 | 기본값 | 설명 |
| --- | --- | --- |
| `content` | `--input`과 택일 | 전체 대사를 하나의 위치 인자로 전달하며 기존 태그를 유지 |
| `--input PATH` | `content`와 택일 | UTF-8 일반 텍스트 파일 읽기(BOM 지원, 줄바꿈 유지) |
| `--voice VOICE` | Talia | Voice ID 전달, OpenRouter에서는 프리셋 이름도 사용 가능 |
| `--provider` | `auto` | `auto`, `elevenlabs`, 또는 `openrouter` |
| `--output PATH` | 임시 MP3 | 확장자로 형식 결정(`.mp3`, `.pcm` 지원) |
| `--language` | 자동 감지 | ISO 639-1 두 글자 언어 코드(예: `zh`, `en`) |
| `--stability` | 서버 기본값 | `0–1`, 값이 높을수록 안정적이고 낮을수록 변화가 커짐 |
| `--similarity` | 서버 기본값 | `0–1`, `similarity_boost`에 매핑 |
| `--seed` | 미지정 | `0–4294967295`, 동일 입력에 대해 최대한 유사한 결과를 재현(완전 일치는 미보장) |
| `--help` | — | 인자 도움말 보기 |

대사가 하이픈(`-`)으로 시작하면 모든 옵션을 앞에 두고 `--`로 대사를 구분하세요. 예: `python3 scripts/elevenlabs-tts.py --provider openrouter -- '--help 는 도움말 옵션입니다.'`.

지원하는 두 형식은 MP3(44100 Hz, 128 kbps)와 원본 PCM(24000 Hz, 16비트 리틀 엔디안 모노, WAV 헤더 없음)입니다. 상대 경로는 호출 시점의 작업 디렉터리를 기준으로 계산됩니다. 스크립트는 상위 디렉터리를 자동으로 생성하며, 같은 이름의 파일이 이미 있으면 기존 파일을 보존하고 오류를 반환합니다.

표준 출력(stdout)에는 성공적으로 생성된 파일의 절대 경로만 출력되어 다른 프로그램에서 읽기 쉽습니다. 상태 메시지, 오류 상세 내용 및 사용 가능한 요청 ID는 표준 오류(stderr)에 기록됩니다. 종료 코드 `0`은 성공, `1`은 합성·설정·파일 오류, `2`는 인자 오류를 뜻합니다. 요청이 실패해도 자동으로 재시도하거나 공급자를 전환하거나 음성을 교체하지 않습니다.

## Voice Library 공개 음성 사용

1. 로컬 음성 표에서 검색하거나 [Voice Library](https://elevenlabs.io/app/voice-library)에서 Voice ID를 복사합니다.
2. 명령줄에서 ID를 그대로 `--voice`에 전달합니다. 표에 없는 ID도 그대로 사용할 수 있으며, 스크립트는 표를 조회하거나 이름을 검증하거나 온라인 디렉터리를 검색하지 않으며 My Voices도 수정하지 않습니다.
3. Skill을 통해 사용할 때는 공유 링크를 바로 제공해도 됩니다. Agent가 `?voiceId=VOICE_ID`의 값이나 `/app/voice-lab/share/OWNER_ID/VOICE_ID`의 마지막 경로 세그먼트를 추출합니다. 전체 URL을 스크립트에 직접 전달하지 마세요.

[OpenRouter 공식 안내](https://openrouter.ai/blog/announcements/elevenlabs-on-openrouter/)에 따르면 21개 프리셋 이름과 기타 공개 음성의 ID를 지원합니다. 구형 Default 음성에는 계정 제한이 있으며, [ElevenLabs 공지](https://elevenlabs.io/docs/help-center/product/voices/my-voices/what-are-default-voices)에 따라 2026년 12월 31일에 만료됩니다. 신규 프로젝트에서는 Infinity 음성을 우선 선택하고, 기존 프로젝트는 샘플 음성을 먼저 비교해 보세요.

## Agent Skill로 사용

저장소 루트 디렉터리가 곧 Skill 디렉터리입니다. 전체 저장소를 Agent의 Skills 디렉터리에 `elevenlabs-tts`라는 이름으로 배치하세요(예: `~/.codex/skills/elevenlabs-tts/SKILL.md`). 같은 계층의 `scripts/`, `references/`, `agents/` 디렉터리도 함께 유지해야 합니다. 별도 복사본으로 설치한 경우 인증 정보는 해당 복사본의 `.env` 또는 Agent 프로세스 환경에서 읽어옵니다.

> $elevenlabs-tts로 이 대사를 더빙해 주세요. 오랫동안 기다리다 상대가 돌아오자 안도했지만, 겉으로는 여전히 투덜거리는 상황입니다. "이제야 오면 어떡해, 진짜 안 오는 줄 알았잖아. 됐어, 얼른 들어와, 밖이 추워."

> $elevenlabs-tts로 narration.txt를 부드러운 표준 중국어 여성 목소리로 원문 그대로 읽어 주고, audio/intro.mp3로 출력해 주세요.

> $elevenlabs-tts로 이 대사에 영어 감정 태그를 붙여 주고 텍스트만 반환해 주세요.

> $elevenlabs-tts로 다큐멘터리에 어울리는 중국어 남성 음성 세 가지를 추천하고, 기존 미리 듣기 링크를 알려 주세요.

### 자동 보정 작동 방식

대사만 제공해도 동작합니다. Agent는 캐릭터의 기본 톤에 맞는 음성을 우선 선택하며, 중국어 대사는 중국어 공개 음성을 우선 고려합니다. 청자, 인물 관계, 상황을 함께 알려 주면 Agent가 표면적인 말투와 속마음(서브텍스트)을 더 섬세하게 구분할 수 있습니다. 예를 들어 위 대사는 "진짜 안 오는 줄" 부분에서 목소리를 누그러뜨리고, "됐어" 직전에 비로소 한숨을 내쉬도록 연출할 수 있습니다.

```text
[trying to sound annoyed, hiding her relief] 이제야 오면 어떡해……
[voice softening] 진짜 안 오는 줄 알았잖아.
[exhales] 됐어, [gently] 얼른 들어와, 밖이 추워.
```

| 사용자 요청 | Agent 처리 방식 |
| --- | --- |
| 일반 더빙 | 모든 단어, 숫자, 고유명사, 기존 태그를 유지합니다. 장면에 맞춰 영어 큐를 추가하며, 문장부호나 일반 영어 단어의 강세 대소문자를 소폭 조정할 수 있습니다. 전체가 차분한 경우 태그를 생략할 수 있습니다. |
| 태그 추가만 허용 | 큐만 삽입하고 문장부호, 공백, 줄바꿈, 대소문자를 포함한 모든 원본 문자를 그대로 유지합니다. |
| 원문 그대로 읽기 | 자동 보정을 건너뛰고 원문 그대로 제출합니다. 기존 대괄호 내용은 모델이 여전히 해석할 수 있습니다. |
| 태그 원고만 반환, 음성 조회 또는 기존 샘플 듣기 | 합성 서비스를 호출하지 않고 텍스트나 링크만 반환합니다. |

태그가 붙은 원고만 요청할 때도 허용되는 수정 범위를 지정할 수 있습니다. 예를 들어 "태그만 추가하고 원래 문장부호는 건드리지 말고 텍스트만 반환해 줘"라고 하면 원본 형식을 유지하며 음성을 합성하지 않습니다.

일반 단일 구간 더빙은 기본적으로 한 번만 요청합니다. 자동 보정은 별도의 언어 모델을 호출하지 않고 현재 Agent가 수행합니다. 안정성과 유사도는 별도 지정이 없으면 서버 기본값을 따릅니다. 일상 대화, 감정 폭발, 서정적 내레이션의 연출 방법은 [연기 가이드](references/performance-guide.md)를 참고하세요. [스크립트](scripts/elevenlabs-tts.py)를 직접 실행할 때는 모델이 읽을 최종 텍스트를 직접 전달하세요.

## 엔드포인트 및 자주 묻는 문제

| 공급자 | HTTP POST 엔드포인트 | 모델 | 1회 요청 상한(태그 포함) |
| --- | --- | --- | --- |
| [ElevenLabs](https://elevenlabs.io/docs/api-reference/text-to-speech/stream) | `/v1/text-to-speech/{voice_id}/stream` | `eleven_v4_turbo` | [100,000자](https://elevenlabs.io/docs/changelog/2026/11/23) |
| [OpenRouter](https://openrouter.ai/elevenlabs/eleven-v4-turbo-20260930) | `/api/v1/audio/speech` | `elevenlabs/eleven-v4-turbo` | 10,000자 |

2026년 12월 15일 Eleven v4 Turbo로 실측한 결과, 공식 HTTP 스트리밍 인터페이스는 George로 MP3와 PCM 모두 정상 생성되었습니다. OpenRouter에서는 Talia와 Anna Su의 공개 ID 및 `george` 프리셋 이름이 모두 성공했으며, Anna Su는 MP3와 PCM 출력을 함께 검증했습니다.

- **기본 호출 시 402 오류 반환** — 실측 결과 공식 무료 계정에서 Talia와 Anna Su는 모두 `paid_plan_required`를 반환했습니다. 두 키가 모두 설정되어 있으면 기본 호출은 공식 채널을 우선 사용합니다. OpenRouter가 설정되어 있다면 명령 뒤에 `--provider openrouter`를 추가해 해당 음성을 계속 사용할 수 있습니다.
- **음성을 찾을 수 없거나 권한 없음** — Voice ID의 대소문자, 선택한 공급자, 요금제, 공개 음성의 등록 상태를 확인하세요. 공식 직접 연결에서는 Voice ID를 사용해야 합니다. 사용자 지정 중계 서버도 `/audio/speech` 및 해당 ElevenLabs 파라미터를 지원해야 합니다.
- **말하기 속도 조절** — [OpenRouter 안내](https://openrouter.ai/blog/announcements/elevenlabs-on-openrouter/)에 따르면 v4 Turbo는 수치 기반 속도 조절을 지원하지 않습니다. `[slowly]` 같은 템포 큐를 시도할 수 있지만 정확한 배속은 보장되지 않습니다. 스크립트에는 모델, 음높이(피치), 음량 전환 인자가 없습니다.
- **긴 텍스트 글자 수 초과** — 자연스러운 문단 단위로 파일을 나누어 동일한 Voice ID로 제출하세요. 스크립트는 자동 분할을 지원하지 않습니다.
- **파일이 이미 존재함** — 다른 출력 파일 이름을 지정하거나 `--output`을 생략해 새 임시 파일을 생성하세요.

오프라인 테스트는 API 키 없이 실행할 수 있습니다.

```bash
python3 -m unittest discover -s tests
```
