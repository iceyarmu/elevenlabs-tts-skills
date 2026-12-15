#!/usr/bin/env python3
"""通过 ElevenLabs 或 OpenRouter 的 HTTP 接口使用 Eleven v4 Turbo 合成语音。"""

import argparse
import errno
import http.client
import json
import os
import shlex
import shutil
import sys
import tempfile
import uuid
from contextlib import closing
from pathlib import Path
from urllib.parse import quote, urlsplit

DEFAULT_VOICE = "OZ0L6eISlOejga3XjDFt"
DEFAULT_BASE = "https://openrouter.ai/api/v1"
ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
KEYS = {"elevenlabs": "ELEVENLABS_API_KEY", "openrouter": "OPENROUTER_API_KEY"}
BASE = "OPENROUTER_API_BASE"
LIMITS = {"elevenlabs": 100_000, "openrouter": 10_000}
FORMATS = {"mp3": "mp3_44100_128", "pcm": "pcm_24000"}


class SynthesisError(Exception):
    """可直接向调用者报告的合成错误。"""


class TTSParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, f"参数错误，{message}\n")


def parse_args(argv):
    parser = TTSParser(description=__doc__, allow_abbrev=False)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("content", nargs="?", help="要朗读的文本，可含英文音频标签")
    source.add_argument("--input", type=Path, metavar="PATH", help="从 UTF-8 纯文本文件读取台词")
    parser.add_argument(
        "--voice", default=DEFAULT_VOICE, help="Voice ID，默认 Talia。OpenRouter 也接受预设名称"
    )
    parser.add_argument("--provider", choices=("auto", *KEYS), default="auto", help="默认自动选择，优先官方")
    parser.add_argument("--output", type=Path, help="输出 .mp3 或 .pcm，省略时在临时目录创建 MP3")
    parser.add_argument("--language", help="ISO 639-1 语言代码，如 zh、en，默认自动识别")
    parser.add_argument("--stability", type=float, help="稳定性，0–1")
    parser.add_argument("--similarity", type=float, help="音色相似度，0–1")
    parser.add_argument("--seed", type=int, help="随机种子，0–4294967295")
    args = parser.parse_args(argv)
    if args.input is not None:
        try:
            with args.input.open(encoding="utf-8-sig", newline="") as file:
                args.content = file.read(max(LIMITS.values()) + 1)
        except UnicodeDecodeError:
            parser.error(f"输入文件需要使用 UTF-8 编码，{args.input}")
        except OSError as exc:
            parser.error(f"无法读取输入文件，{exc}")
    if not args.content.strip():
        parser.error("合成文本不能为空")
    args.format = args.output.suffix.lower()[1:] if args.output is not None else "mp3"
    if args.format not in FORMATS:
        parser.error("--output 仅支持 .mp3 或 .pcm")
    for name in ("stability", "similarity"):
        value = getattr(args, name)
        if value is not None and not 0 <= value <= 1:
            parser.error(f"--{name} 必须在 0–1 之间")
    if args.seed is not None and not 0 <= args.seed <= 4294967295:
        parser.error("--seed 必须在 0–4294967295 之间")
    if args.language is not None:
        if not (len(args.language) == 2 and args.language.isascii() and args.language.isalpha()):
            parser.error("--language 需要两个字母的语言代码，如 zh 或 en")
        args.language = args.language.lower()
    return args


def load_config():
    values = {key: os.getenv(key, "").strip() for key in (*KEYS.values(), BASE)}
    if not any(values[key] for key in KEYS.values()) and ENV_FILE.is_file():
        for line in ENV_FILE.read_text(encoding="utf-8-sig").splitlines():
            name, sep, value = line.strip().removeprefix("export ").partition("=")
            name = name.strip()
            if sep and name in values:
                parts = shlex.split(value, comments=True)
                values[name] = parts[0].strip() if parts else ""
        values[BASE] = os.getenv(BASE, "").strip() or values[BASE]
    return values


def select_provider(provider, config):
    if provider == "auto":
        for name, key in KEYS.items():
            if config[key]:
                return name
        raise SynthesisError("请设置 ELEVENLABS_API_KEY 或 OPENROUTER_API_KEY")
    if not config[KEYS[provider]]:
        raise SynthesisError(f"使用 {provider} 需要设置 {KEYS[provider]}")
    return provider


def router_url(base):
    url = urlsplit(base or DEFAULT_BASE)
    if (
        url.scheme not in ("http", "https")
        or not url.hostname
        or url.username is not None
        or url.query
        or url.fragment
        or "\\" in url.netloc
    ):
        raise SynthesisError(f"{BASE} 应为不含凭据、查询参数和片段的 HTTP(S) 基础地址")
    return url._replace(path=url.path.rstrip("/") + "/audio/speech")


def build_request(args, provider, config):
    options = {}
    if args.language:
        options["language_code"] = args.language
    if args.seed is not None:
        options["seed"] = args.seed
    settings = {}
    if args.stability is not None:
        settings["stability"] = args.stability
    if args.similarity is not None:
        settings["similarity_boost"] = args.similarity
    if settings:
        options["voice_settings"] = settings

    headers = {"Content-Type": "application/json"}
    key = config[KEYS[provider]]
    fmt = FORMATS[args.format]
    if provider == "elevenlabs":
        voice = quote(args.voice, safe="")
        url = urlsplit(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/stream?output_format={fmt}")
        headers["xi-api-key"] = key
        payload = {"model_id": "eleven_v4_turbo", "text": args.content, **options}
    else:
        url = router_url(config[BASE])
        headers["Authorization"] = f"Bearer {key}"
        payload = {
            "model": "elevenlabs/eleven-v4-turbo",
            "input": args.content,
            "voice": args.voice,
            "response_format": args.format,
            "provider": {"options": {"elevenlabs": {"output_format": fmt, **options}}},
        }
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    return url, headers, body


def error_detail(raw, *, require_json=False):
    text = raw.decode("utf-8-sig", errors="replace").strip()
    try:
        data = json.loads(text)
    except (ValueError, RecursionError):
        return None if require_json else (text or "服务端未返回错误详情")
    if not isinstance(data, dict):
        return text
    request_id = data.get("request_id")
    detail = data.get("detail", data.get("error", data))
    if not isinstance(detail, dict):
        return f"request_id={request_id} {detail}" if request_id else str(detail)
    request_id = detail.get("request_id") or request_id
    fields = [
        f"request_id={request_id}" if request_id else None,
        detail.get("code") or detail.get("status"),
        detail.get("message"),
    ]
    metadata = detail.get("metadata")
    if isinstance(metadata, dict):
        fields.append(metadata.get("raw"))
    return " ".join(str(item) for item in fields if item) or text


def mp3_frame_size(header):
    """只识别请求的 MPEG-1 Layer III，44100 Hz、128 kbps，帧长含可选填充字节。"""
    if len(header) < 4 or header[:2] not in (b"\xff\xfa", b"\xff\xfb") or (header[2] & 0xFC) != 0x90:
        return 0
    return 144 * 128000 // 44100 + ((header[2] >> 1) & 1)


def check_mp3(audio, context):
    """跳过 ID3v2 标签，检查音频帧边界，防止把只有标签或截断的响应发布为 MP3。"""
    end = audio.tell()
    audio.seek(0)
    tag = audio.read(10)
    offset = 0
    if tag.startswith(b"ID3"):
        if len(tag) < 10 or max(tag[6:]) >= 128:
            raise SynthesisError(f"{context} MP3 标签无效")
        # ID3v2 的大小字段每字节使用 7 位，不包括头部和可选的尾部。
        for byte in tag[6:]:
            offset = (offset << 7) | byte
        offset += 20 if tag[3] == 4 and tag[5] & 0x10 else 10
    audio.seek(offset)
    first_frame = offset
    while offset < end:
        header = audio.read(4)
        # 少数编码器会在最后一帧之后写入固定长度的 ID3v1 标签。
        if offset > first_frame and end - offset == 128 and header.startswith(b"TAG"):
            return
        size = mp3_frame_size(header)
        if not size or offset + size > end:
            raise SynthesisError(f"{context} MP3 音频帧无效或不完整")
        audio.read(size - 4)
        offset += size
    if offset == first_frame:
        raise SynthesisError(f"{context} 未收到 MP3 音频帧")


def check_pcm_prefix(block, context):
    # 裸 PCM 无文件头。连续两帧匹配时才视为 MP3，避免误判单个采样。
    size = mp3_frame_size(block)
    if (
        block.startswith((b"ID3", b"OggS", b"fLaC"))
        or (block.startswith(b"RIFF") and block[8:12] == b"WAVE")
        or (size and mp3_frame_size(block[size : size + 4]))
    ):
        raise SynthesisError(f"{context} 预期裸 PCM，收到其他格式的音频")


def receive_audio(response, target, fmt):
    request_id = (
        response.getheader("request-id")
        or response.getheader("x-request-id")
        or response.getheader("x-openrouter-request-id")
        or response.getheader("x-generation-id")
    )
    context = f"HTTP {response.status}"
    if request_id:
        context += f" request_id={request_id}"
    content_type = response.getheader("Content-Type", "").partition(";")[0].strip().lower()
    try:
        if response.status != 200 or content_type.startswith("text/") or "json" in content_type:
            detail = error_detail(response.read(65536))
            raise SynthesisError(f"{context} {detail}")
        block = response.read(65536)
        if not block:
            raise SynthesisError(f"{context} 未收到音频数据")
        # 部分中转在 HTTP 200 下将错误 JSON 标为二进制响应。裸 PCM 没有文件头可供验证。
        prefix = block.removeprefix(b"\xef\xbb\xbf").lstrip()
        if prefix[:16].lower().startswith((b"<!doctype html", b"<html", b"<?xml")):
            raise SynthesisError(f"{context} 收到网页或 XML，预期音频")
        if prefix.startswith((b"{", b"[")):
            detail = error_detail(prefix, require_json=True)
            if detail is not None:
                raise SynthesisError(f"{context} {detail}")
            if prefix[1:].lstrip().startswith((b'"error"', b'"detail"', b'"message"')):
                raise SynthesisError(f"{context} 收到不完整的 JSON 错误响应")
        if fmt == "pcm":
            check_pcm_prefix(block, context)
        while block:
            target.write(block)
            block = response.read(65536)
    except (OSError, http.client.HTTPException) as exc:
        raise SynthesisError(f"{context} 音频传输失败，{exc}") from exc
    if response.length or (fmt == "pcm" and target.tell() % 2):
        raise SynthesisError(f"{context} 音频数据不完整")
    if fmt == "mp3":
        check_mp3(target, context)


def publish_audio(pending, out):
    """优先原子发布。在不支持硬链接的卷上独占创建目标文件。"""
    try:
        os.link(pending, out)
        return
    except OSError as exc:
        if exc.errno not in (errno.ENOTSUP, errno.ENOSYS, errno.EPERM, errno.EXDEV):
            raise
    mode = pending.stat().st_mode & 0o777
    target = None
    try:
        with (
            pending.open("rb") as source,
            open(out, "xb", opener=lambda path, flags: os.open(path, flags, mode)) as target,
        ):
            shutil.copyfileobj(source, target)
    except BaseException:
        if target is not None:
            out.unlink(missing_ok=True)
        raise


def synthesize(args, provider, config):
    if len(args.content) > LIMITS[provider]:
        raise SynthesisError(f"{provider} 单次最多 {LIMITS[provider]} 字符（含标签），请分段提交")
    url, headers, body = build_request(args, provider, config)
    connection = http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection
    path = url.path + ("?" + url.query if url.query else "")
    out = args.output or Path(tempfile.gettempdir()) / f"elevenlabs-tts-{uuid.uuid4().hex}.mp3"
    if os.path.lexists(out):
        raise SynthesisError(f"目标已存在，请另选文件名 {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent, suffix=".part") as directory:
        pending = Path(directory) / "audio"
        with closing(connection(url.hostname, url.port, timeout=300)) as client:
            client.request("POST", path, body=body, headers=headers)
            with client.getresponse() as response, pending.open("x+b") as target:
                receive_audio(response, target, args.format)
        if args.output is None:
            pending.chmod(0o600)
        publish_audio(pending, out)
    return out.absolute()


def main(argv=None):
    args = parse_args(argv)
    config = {}
    try:
        config = load_config()
        provider = select_provider(args.provider, config)
        out = synthesize(args, provider, config)
    except (SynthesisError, OSError, http.client.HTTPException, ValueError, OverflowError) as exc:
        message = str(exc)
        # 先脱敏再截断，避免在截断处暴露部分凭据。
        for secret in sorted(config.values(), key=len, reverse=True):
            if secret:
                message = message.replace(secret, "***")
        print(f"合成失败，{' '.join(message.split())[:500]}", file=sys.stderr)
        return 1
    print(f"合成成功，{provider}，Eleven v4 Turbo，{FORMATS[args.format]}", file=sys.stderr)
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
