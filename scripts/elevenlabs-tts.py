#!/usr/bin/env python3
"""Synthesize speech with Eleven v4 Turbo via the ElevenLabs or OpenRouter HTTP API."""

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
    """Synthesis error that can be reported directly to the caller."""


class TTSParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, f"Argument error: {message}\n")


def parse_args(argv):
    parser = TTSParser(description=__doc__, allow_abbrev=False)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("content", nargs="?", help="Text to speak; may include English audio tags")
    source.add_argument(
        "--input", type=Path, metavar="PATH", help="Read script from a UTF-8 plain text file"
    )
    parser.add_argument(
        "--voice",
        default=DEFAULT_VOICE,
        help="Voice ID (default: Talia). OpenRouter also accepts preset names",
    )
    parser.add_argument(
        "--provider",
        choices=("auto", *KEYS),
        default="auto",
        help="Provider to use (default: auto, preferring ElevenLabs)",
    )
    parser.add_argument(
        "--output", type=Path, help="Output .mp3 or .pcm path; defaults to a temporary MP3"
    )
    parser.add_argument(
        "--language", help="ISO 639-1 language code (e.g., zh, en); auto-detected by default"
    )
    parser.add_argument("--stability", type=float, help="Stability, 0-1")
    parser.add_argument("--similarity", type=float, help="Voice similarity, 0-1")
    parser.add_argument("--seed", type=int, help="Random seed, 0-4294967295")
    args = parser.parse_args(argv)
    if args.input is not None:
        try:
            with args.input.open(encoding="utf-8-sig", newline="") as file:
                args.content = file.read(max(LIMITS.values()) + 1)
        except UnicodeDecodeError:
            parser.error(f"Input file must be UTF-8 encoded: {args.input}")
        except OSError as exc:
            parser.error(f"Failed to read input file: {exc}")
    if not args.content.strip():
        parser.error("Input text cannot be empty")
    args.format = args.output.suffix.lower()[1:] if args.output is not None else "mp3"
    if args.format not in FORMATS:
        parser.error("--output only supports .mp3 or .pcm")
    for name in ("stability", "similarity"):
        value = getattr(args, name)
        if value is not None and not 0 <= value <= 1:
            parser.error(f"--{name} must be between 0 and 1")
    if args.seed is not None and not 0 <= args.seed <= 4294967295:
        parser.error("--seed must be between 0 and 4294967295")
    if args.language is not None:
        if not (len(args.language) == 2 and args.language.isascii() and args.language.isalpha()):
            parser.error("--language requires a two-letter language code such as zh or en")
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
        raise SynthesisError("Set ELEVENLABS_API_KEY or OPENROUTER_API_KEY")
    if not config[KEYS[provider]]:
        raise SynthesisError(f"{KEYS[provider]} is required when using {provider}")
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
        raise SynthesisError(
            f"{BASE} must be an HTTP(S) base URL without credentials, query parameters, or fragments"
        )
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
        return None if require_json else (text or "Server returned no error details")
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
    """Match requested MPEG-1 Layer III, 44100 Hz, 128 kbps frames including optional padding."""
    if len(header) < 4 or header[:2] not in (b"\xff\xfa", b"\xff\xfb") or (header[2] & 0xFC) != 0x90:
        return 0
    return 144 * 128000 // 44100 + ((header[2] >> 1) & 1)


def check_mp3(audio, context):
    """Skip ID3v2 tags and check frame boundaries so tag-only or truncated audio is not published."""
    end = audio.tell()
    audio.seek(0)
    tag = audio.read(10)
    offset = 0
    if tag.startswith(b"ID3"):
        if len(tag) < 10 or max(tag[6:]) >= 128:
            raise SynthesisError(f"{context} invalid MP3 tag")
        # ID3v2 synchsafe size uses 7 bits per byte and excludes the header and optional footer.
        for byte in tag[6:]:
            offset = (offset << 7) | byte
        offset += 20 if tag[3] == 4 and tag[5] & 0x10 else 10
    audio.seek(offset)
    first_frame = offset
    while offset < end:
        header = audio.read(4)
        # Some encoders append a fixed 128-byte ID3v1 tag after the final audio frame.
        if offset > first_frame and end - offset == 128 and header.startswith(b"TAG"):
            return
        size = mp3_frame_size(header)
        if not size or offset + size > end:
            raise SynthesisError(f"{context} invalid or incomplete MP3 audio frame")
        audio.read(size - 4)
        offset += size
    if offset == first_frame:
        raise SynthesisError(f"{context} no MP3 audio frames received")


def check_pcm_prefix(block, context):
    # Raw PCM has no header. Require two consecutive MP3 frames to avoid single-sample false positives.
    size = mp3_frame_size(block)
    if (
        block.startswith((b"ID3", b"OggS", b"fLaC"))
        or (block.startswith(b"RIFF") and block[8:12] == b"WAVE")
        or (size and mp3_frame_size(block[size : size + 4]))
    ):
        raise SynthesisError(f"{context} expected raw PCM, received another audio format")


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
            raise SynthesisError(f"{context} no audio data received")
        # Some relays return error JSON as binary under HTTP 200; raw PCM has no header to validate.
        prefix = block.removeprefix(b"\xef\xbb\xbf").lstrip()
        if prefix[:16].lower().startswith((b"<!doctype html", b"<html", b"<?xml")):
            raise SynthesisError(f"{context} received HTML or XML instead of audio")
        if prefix.startswith((b"{", b"[")):
            detail = error_detail(prefix, require_json=True)
            if detail is not None:
                raise SynthesisError(f"{context} {detail}")
            if prefix[1:].lstrip().startswith((b'"error"', b'"detail"', b'"message"')):
                raise SynthesisError(f"{context} received an incomplete JSON error response")
        if fmt == "pcm":
            check_pcm_prefix(block, context)
        while block:
            target.write(block)
            block = response.read(65536)
    except (OSError, http.client.HTTPException) as exc:
        raise SynthesisError(f"{context} audio transfer failed: {exc}") from exc
    if response.length or (fmt == "pcm" and target.tell() % 2):
        raise SynthesisError(f"{context} incomplete audio data")
    if fmt == "mp3":
        check_mp3(target, context)


def publish_audio(pending, out):
    """Prefer atomic hard-link publication; fall back to exclusive file creation when unsupported."""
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
        raise SynthesisError(
            f"{provider} allows at most {LIMITS[provider]} characters (including tags); split the input"
        )
    url, headers, body = build_request(args, provider, config)
    connection = http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection
    path = url.path + ("?" + url.query if url.query else "")
    out = args.output or Path(tempfile.gettempdir()) / f"elevenlabs-tts-{uuid.uuid4().hex}.mp3"
    if os.path.lexists(out):
        raise SynthesisError(f"Output path already exists; choose a different filename: {out}")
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
        # Redact secrets before truncating so partial credentials cannot leak at the cutoff.
        for secret in sorted(config.values(), key=len, reverse=True):
            if secret:
                message = message.replace(secret, "***")
        print(f"Synthesis failed: {' '.join(message.split())[:500]}", file=sys.stderr)
        return 1
    print(f"Synthesis succeeded: {provider}, Eleven v4 Turbo, {FORMATS[args.format]}", file=sys.stderr)
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
