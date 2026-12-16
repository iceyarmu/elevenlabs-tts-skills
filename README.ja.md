# ElevenLabs TTS Skill

[English](README.md) · [简体中文](README.zh-CN.md) · [한국어](README.ko.md) · **日本語**

**Eleven v4 Turbo** を使用して、中国語や多言語のセリフを MP3 または生 PCM（raw PCM）に合成します。ElevenLabs 公式 API への直接接続と OpenRouter 経由の両方に対応しています。Skill として音声合成を行うと、Agent が人物関係・発話意図・感情の転換点に合わせて音声を選び、強調・間・呼吸を演出します。Python スクリプトを直接実行した場合は、入力テキストをそのまま送信します。

**音声一覧と試聴：** [Infinity（19 種、デフォルト音声 Talia を含む）](references/voices-infinity.md) · [中国語公開音声（20 種）](references/voices-chinese.md) · [OpenRouter プリセット（21 種）](references/voices-premade.md) · [公式 Voice Library](https://elevenlabs.io/app/voice-library)

**自動演出とサンプル：** [演技ガイドと中国語スクリプト例](references/performance-guide.md) · [16 カテゴリのオーディオタグと演技ヒント](references/audio-tags.md)

## クイックスタート

Python 3.9 以上が必要です。スクリプトは標準ライブラリのみを使用するため、SDK のインストールは不要です。以下のコマンドはリポジトリのルートディレクトリから実行してください。

### 1. プロバイダーの設定

[SKILL.md](SKILL.md) と同じ階層に `.env` を作成して認証情報を 1 セット記入するか、同名の環境変数を設定します。実際の API キーをコミットしたり、Agent に送信したりしないでください。

**ElevenLabs 公式直接接続** — [公式 API キーを取得](https://elevenlabs.io/app/settings/api-keys)

```dotenv
ELEVENLABS_API_KEY=your-elevenlabs-api-key
```

**OpenRouter 経由** — [OpenRouter API キーを取得](https://openrouter.ai/settings/keys)

```dotenv
OPENROUTER_API_KEY=your-openrouter-api-key
# 任意。以下はデフォルト値です
OPENROUTER_API_BASE=https://openrouter.ai/api/v1
```

スクリプトはプロセス環境変数を優先して読み込み、両方のキーが空の場合のみ Skill ルート直下の `.env` を参照します。両方のキーが利用可能な場合は公式接続が優先されます。OpenRouter を明示的に使う場合は `--provider openrouter` を指定してください。指定したプロバイダーの認証情報が不足している場合は即座にエラーになります。

カスタムの `OPENROUTER_API_BASE` を指定する場合は信頼できるベース URL を設定し、バージョンやプロキシのパス接頭辞を残してください。末尾に `/audio/speech` が自動付与されます。プロセス環境変数に空でない値がある場合はファイル設定より優先されます。中継先にはテキストと OpenRouter キーが送信されるため、リモートエンドポイントには HTTPS を使用してください。ElevenLabs 公式キーは `api.elevenlabs.io` にのみ送信されます。

### 2. 最初の音声を生成する

```bash
python3 scripts/elevenlabs-tts.py 'こんにちは、今日は日差しがとても気持ちいいですね。'
```

デフォルトでは **Talia**（`OZ0L6eISlOejga3XjDFt`）を使用します。成功すると、ターミナルに短いステータスとシステムの一時ディレクトリ内の MP3 絶対パスが表示されます。一時ファイルはスクリプト終了後も残ります。長期保存する場合は `--output` を指定してください。

音声合成はテキストを送信し、課金が発生する場合があります。Talia は Voice Library の Infinity 音声です。[公式ドキュメント](https://elevenlabs.io/docs/eleven-creative/voices/voice-library)によると、無料アカウントでは API から Voice Library の音声を利用できません。公式アカウントが無料プランで OpenRouter を設定済みの場合は、上のコマンドに `--provider openrouter` を追加して Talia を利用できます。

## よく使うコマンド

**Anna Su で中国語のセリフを生成**

```bash
python3 scripts/elevenlabs-tts.py '[excited]你终于回来啦！' \
  --voice 9lHjugDhwqoxA5MhX0az --output welcome.mp3
```

**ファイルから普通話（標準中国語）ナレーションを生成**

```bash
python3 scripts/elevenlabs-tts.py --input 'ナレーション 原稿.txt' \
  --voice MI36FIkp9wRP7cpWKPTl --language zh \
  --stability 0.5 --similarity 0.75 --seed 42 \
  --output audio/narration.mp3
```

**OpenRouter でプリセット名を使用**

```bash
python3 scripts/elevenlabs-tts.py 'Welcome back!' \
  --provider openrouter --voice george --output english.mp3
```

**公式チャネルで生 PCM を出力**

```bash
python3 scripts/elevenlabs-tts.py '案内に合わせてゆっくり呼吸してください。' \
  --provider elevenlabs --voice JBFqnCBsd6RMkjVDRZzb --output audio/guide.pcm
```

## コマンドライン引数

| 引数 | デフォルト値 | 用途 |
| --- | --- | --- |
| `content` | `--input` と択一 | セリフ全体を 1 つの位置引数として渡す。既存のタグを保持 |
| `--input PATH` | `content` と択一 | UTF-8 プレーンテキストを読み込む（BOM 対応、改行保持） |
| `--voice VOICE` | Talia | Voice ID を指定。OpenRouter ではプリセット名も指定可能 |
| `--provider` | `auto` | `auto`、`elevenlabs`、または `openrouter` |
| `--output PATH` | 一時 MP3 | 拡張子で形式を決定（`.mp3`、`.pcm` に対応） |
| `--language` | 自動判定 | ISO 639-1 の 2 文字言語コード（例：`zh`、`en`） |
| `--stability` | サーバー既定値 | `0–1`。高いほど安定しやすく、低いほど変化が大きくなる |
| `--similarity` | サーバー既定値 | `0–1`。`similarity_boost` にマッピング |
| `--seed` | 未指定 | `0–4294967295`。同一入力の再現性を高める（完全一致は保証されない） |
| `--help` | — | 引数のヘルプを表示 |

セリフがハイフンで始まる場合は、すべてのオプションを先に並べ、`--` でセリフと区切ってください。例：`python3 scripts/elevenlabs-tts.py --provider openrouter -- '--help はヘルプオプションです。'`。

対応する 2 形式は MP3（44100 Hz、128 kbps）と生 PCM（24000 Hz、16 ビットリトルエンディアン・モノラル、WAV ヘッダーなし）です。相対パスは呼び出し時のカレントディレクトリを基準に解決されます。親ディレクトリは自動作成され、同名のファイルがすでに存在する場合は既存ファイルを保持したままエラー終了します。

標準出力には生成に成功したファイルの絶対パスのみが出力されるため、他のプログラムから扱いやすくなっています。ステータス、エラー詳細、利用可能なリクエスト ID は標準エラー出力に書き込まれます。終了コードは `0` が成功、`1` が合成・設定・ファイルエラー、`2` が引数エラーです。失敗時の自動リトライ、プロバイダーの自動切り替え、音声の代替は行いません。

## Voice Library の公開音声を使う

1. ローカルの音声一覧テーブルで検索するか、[Voice Library](https://elevenlabs.io/app/voice-library) から Voice ID をコピーします。
2. コマンドラインでは ID をそのまま `--voice` に渡します。テーブル外の ID もそのまま利用でき、スクリプトはテーブル参照・名前検証・オンライン検索を行わず、My Voices も変更しません。
3. Skill 経由で使う場合は共有リンクを直接渡すこともできます。Agent が `?voiceId=VOICE_ID` の値、または `/app/voice-lab/share/OWNER_ID/VOICE_ID` の末尾セグメントを抽出します。URL 全体をスクリプトに直接渡さないでください。

[OpenRouter 公式案内](https://openrouter.ai/blog/announcements/elevenlabs-on-openrouter/)では、21 種のプリセット名とその他の公開音声 ID がサポートされています。旧 Default 音声にはアカウント制限があり、[ElevenLabs の告知](https://elevenlabs.io/docs/help-center/product/voices/my-voices/what-are-default-voices)により 2026 年 12 月 31 日に提供終了となります。新規プロジェクトでは Infinity 音声を優先的に選び、既存プロジェクトは事前にサンプル音声を比較してください。

## Agent Skill として使う

リポジトリのルートディレクトリがそのまま Skill ディレクトリです。リポジトリ全体を Agent の Skills ディレクトリに `elevenlabs-tts` という名前で配置してください（例：`~/.codex/skills/elevenlabs-tts/SKILL.md`）。同階層の `scripts/`、`references/`、`agents/` もそのまま保持します。独立したコピーをインストールした場合、認証情報はそのコピー内の `.env` または Agent のプロセス環境変数から読み込まれます。

> $elevenlabs-tts でこのセリフを読み上げてください。ずっと待っていて、相手が戻ってきてようやく安心したものの、口ではまだ文句を言っています。「どうして今ごろ帰ってくるの。もう帰ってこないかと思ったじゃない。もういい、早く入って、外は寒いよ。」

> $elevenlabs-tts で narration.txt を優しい普通話の女性音声にし、原文そのまま読み上げて audio/intro.mp3 に出力してください。

> $elevenlabs-tts でこのセリフに英語の感情タグを付けて、テキストだけ返してください。

> $elevenlabs-tts でドキュメンタリー向きの中国語男性音声を 3 つおすすめして、既存の試聴リンクを教えてください。

### 自動演出の仕組み

セリフだけを渡しても利用できます。Agent はキャラクターの基本トーンに合った音声を優先的に選び、中国語のセリフでは中国語公開音声を優先します。聞き手・人物関係・シチュエーションも伝えると、言葉の表面的なニュアンスと本音（サブテキスト）をさらに区別できます。たとえば上のセリフでは「もう帰ってこないかと」で声を和らげ、「もういい」の直前でほっと息を吐く演出ができます。

```text
[trying to sound annoyed, hiding her relief]どうして今ごろ帰ってくるの……
[voice softening]もう帰ってこないかと思ったじゃない。
[exhales]もういい、[gently]早く入って、外は寒いよ。
```

| ユーザーのリクエスト | Agent の処理 |
| --- | --- |
| 通常の音声合成 | すべての語句・数字・固有名詞・既存タグを保持します。シーンに合わせて英語の演出ヒントを追加し、句読点や通常の英単語の強調用大文字を微調整することがあります。全体が穏やかな場合はタグを付けないこともあります。 |
| タグ追加のみ許可 | 演出ヒントのみを挿入し、句読点・スペース・改行・大文字小文字を含むすべての元文字をそのまま保持します。 |
| 原文そのまま読み上げ | 自動演出をスキップし、そのまま送信します。既存の角括弧内の記述はモデル側で解釈される場合があります。 |
| タグ付き原稿のみ返却、音声検索、既存サンプルの試聴 | 音声合成サービスを呼び出さず、テキストまたはリンクのみを返します。 |

タグ付き原稿だけを依頼する場合も、許可する編集範囲を指定できます。たとえば「タグだけ追加して元の句読点は変えず、テキストだけ返して」と指示すれば、元の書式を保ったまま合成を実行しません。

通常の単一パート合成はデフォルトで 1 回だけ送信されます。自動演出は別の言語モデルを呼び出さず、現在の Agent が直接行います。安定性と類似度はデフォルトでサーバー設定に従います。日常会話、感情の爆発、抒情的なナレーションの扱い方は[演技ガイド](references/performance-guide.md)をご覧ください。[スクリプト](scripts/elevenlabs-tts.py)を直接実行する場合は、モデルに読ませたい最終テキストをそのまま渡してください。

## エンドポイントとよくある質問

| プロバイダー | HTTP POST エンドポイント | モデル | 1 回の上限（タグ含む） |
| --- | --- | --- | --- |
| [ElevenLabs](https://elevenlabs.io/docs/api-reference/text-to-speech/stream) | `/v1/text-to-speech/{voice_id}/stream` | `eleven_v4_turbo` | [100,000 文字](https://elevenlabs.io/docs/changelog/2026/11/23) |
| [OpenRouter](https://openrouter.ai/elevenlabs/eleven-v4-turbo-20260930) | `/api/v1/audio/speech` | `elevenlabs/eleven-v4-turbo` | 10,000 文字 |

2026 年 12 月 15 日に Eleven v4 Turbo で実機確認したところ、公式 HTTP ストリーミング API は George で MP3・PCM ともに正常に生成できました。OpenRouter では Talia・Anna Su の公開 ID および `george` プリセット名がいずれも成功し、Anna Su では MP3 と PCM の両方を確認済みです。

- **デフォルト呼び出しで 402 が返る** — 公式無料アカウントで検証したところ、Talia と Anna Su はいずれも `paid_plan_required` を返しました。両方のキーが存在する場合、デフォルト呼び出しは公式接続を優先します。OpenRouter を設定済みの場合は、コマンドに `--provider openrouter` を追加すればこれらの音声を引き続き利用できます。
- **音声が見つからない／権限がない** — Voice ID の大文字小文字、選択中のプロバイダー、プラン、公開音声の掲載状況を確認してください。公式直接接続では Voice ID を指定する必要があります。カスタム中継を使う場合は `/audio/speech` と対応する ElevenLabs パラメータのサポートも必要です。
- **話速の調整** — [OpenRouter の説明](https://openrouter.ai/blog/announcements/elevenlabs-on-openrouter/)によると、v4 Turbo は数値による速度指定に対応していません。`[slowly]` などのテンポヒントを試すことはできますが、正確な倍速は保証されません。スクリプトにモデル・ピッチ・音量の切り替え引数はありません。
- **長文の文字数上限超過** — 自然な段落ごとにファイルを分け、同じ Voice ID で送信してください。スクリプトは自動分割しません。
- **ファイルがすでに存在する** — 別の出力ファイル名を指定するか、`--output` を省略して新しい一時ファイルを生成してください。

オフラインテストは API キーなしで実行できます。

```bash
python3 -m unittest discover -s tests
```
