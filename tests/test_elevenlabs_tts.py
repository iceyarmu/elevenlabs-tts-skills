"""Offline unit tests using the real HTTP response parser without external network calls."""

import errno
import http.client
import importlib.util
import io
import json
import os
import re
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("tts", ROOT / "scripts/elevenlabs-tts.py")
tts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tts)

DIRECT = {"ELEVENLABS_API_KEY": "test-eleven-secret"}
ROUTER = {"OPENROUTER_API_KEY": "test-router-secret"}
BOTH = {**DIRECT, **ROUTER}
ID3 = b"ID3\x04\0\0\0\0\0\x04test"
# MPEG-1 Layer III, 44.1 kHz, 128 kbps, without and with a single padding byte.
FRAME = b"\xff\xfb\x90\xc4" + bytes(413)
PADDED_FRAME = b"\xff\xfb\x92\xc4" + bytes(414)
MP3 = ID3 + FRAME + PADDED_FRAME
PCM = b"\x00\x01" * 16384
TEXT = "[whispers]  你好。\r\n第二行 🎙️\n"


def response(body=MP3, status=200, mime="audio/mpeg", headers=None):
    fields = {"Content-Type": mime, **(headers or {})}
    if "Transfer-Encoding" not in fields:
        fields.setdefault("Content-Length", str(len(body)))
    lines = [f"HTTP/1.1 {status} Response", *(f"{k}: {v}" for k, v in fields.items()), "", ""]
    sock = Mock()
    sock.makefile.return_value = io.BytesIO("\r\n".join(lines).encode() + body)
    result = http.client.HTTPResponse(sock)
    result.begin()
    return result


class TtsTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.out = self.root / "voice.mp3"
        self.env = self.root / ".env"
        self.connection = Mock()
        for mock in (
            patch.object(tts, "ENV_FILE", self.env),
            patch.object(tts.tempfile, "gettempdir", return_value=str(self.root)),
            patch.object(http.client, "HTTPSConnection", self.connection),
            patch.object(http.client, "HTTPConnection", self.connection),
        ):
            mock.start()
            self.addCleanup(mock.stop)

    def invoke(self, *argv, env=DIRECT, reply=None):
        self.connection.reset_mock()
        reply = reply or response()
        self.addCleanup(reply.close)
        self.connection.return_value.getresponse.return_value = reply
        out, err = io.StringIO(), io.StringIO()
        with patch.dict(os.environ, env, clear=True), redirect_stdout(out), redirect_stderr(err):
            try:
                code = tts.main(list(argv))
            except SystemExit as exc:
                code = exc.code
        self.stderr = err.getvalue()
        self.stdout = out.getvalue()
        if code:
            self.assertEqual(self.stdout, "")
            self.assertTrue(self.stderr.strip())
        for key in BOTH.values():
            self.assertNotIn(key, self.stderr + self.stdout)
        self.assertFalse(list(self.root.rglob("*.part")))
        return code

    def request(self):
        self.connection.assert_called_once()
        mock = self.connection.return_value.request
        mock.assert_called_once()
        self.assertEqual(mock.call_args.args[0], "POST")
        kwargs = mock.call_args.kwargs
        self.assertEqual(kwargs["headers"]["Content-Type"], "application/json")
        return mock.call_args.args[1], kwargs["headers"], json.loads(kwargs["body"])

    def test_content_only_and_default_voice(self):
        paths = set()
        for _ in range(2):
            self.assertEqual(self.invoke(TEXT, env={**BOTH, "OPENROUTER_API_BASE": "bad"}), 0)
            self.assertEqual(self.connection.call_args.args[0], "api.elevenlabs.io")
            path, headers, body = self.request()
            self.assertEqual(
                path, "/v1/text-to-speech/OZ0L6eISlOejga3XjDFt/stream?output_format=mp3_44100_128"
            )
            self.assertEqual(body, {"model_id": "eleven_v4_turbo", "text": TEXT})
            self.assertEqual(headers["xi-api-key"], DIRECT["ELEVENLABS_API_KEY"])
            self.assertNotIn("Authorization", headers)
            output = Path(self.stdout.strip())
            self.assertEqual(self.stdout, f"{output}\n")
            self.assertEqual(output.parent, self.root)
            self.assertEqual(output.suffix, ".mp3")
            self.assertEqual(output.read_bytes(), MP3)
            if os.name != "nt":
                self.assertEqual(output.stat().st_mode & 0o777, 0o600)
            self.assertIn("elevenlabs", self.stderr)
            paths.add(output)
        self.assertEqual(len(paths), 2)

    def test_official_options_file_input_and_pcm(self):
        source = self.root / "旁白 文本.txt"
        source.write_bytes(TEXT.encode("utf-8-sig"))
        dest = self.root / "音频" / "配音.PCM"
        code = self.invoke(
            "--provider",
            "elevenlabs",
            "--voice",
            "Aa /?#+",
            "--language",
            "ZH",
            "--seed",
            "0",
            "--similarity",
            "1",
            "--stability",
            "0",
            "--input",
            str(source),
            "--output",
            str(dest),
            env=BOTH,
            reply=response(PCM, mime="audio/pcm"),
        )
        self.assertEqual(code, 0)
        path, _, body = self.request()
        self.assertEqual(path, "/v1/text-to-speech/Aa%20%2F%3F%23%2B/stream?output_format=pcm_24000")
        self.assertEqual(
            body,
            {
                "text": TEXT,
                "language_code": "zh",
                "model_id": "eleven_v4_turbo",
                "seed": 0,
                "voice_settings": {"stability": 0, "similarity_boost": 1},
            },
        )
        self.assertEqual(dest.read_bytes(), PCM)
        self.assertEqual(source.read_bytes(), TEXT.encode("utf-8-sig"))
        self.assertEqual(self.stdout.strip(), str(dest))

    def test_dialogue_that_looks_like_a_cli_option(self):
        line = "--input=dialogue.txt"
        self.assertEqual(self.invoke("--provider", "openrouter", "--", line, env=BOTH), 0)
        self.assertEqual(self.request()[2]["input"], line)

    def test_openrouter_default_base_and_preset(self):
        self.assertEqual(self.invoke(TEXT, "--voice", "GeOrGe", env=ROUTER), 0)
        path, headers, body = self.request()
        self.assertEqual(self.connection.call_args.args[0], "openrouter.ai")
        self.assertEqual(path, "/api/v1/audio/speech")
        self.assertEqual(headers["Authorization"], "Bearer " + ROUTER["OPENROUTER_API_KEY"])
        self.assertNotIn("xi-api-key", headers)
        self.assertEqual(
            body,
            {
                "model": "elevenlabs/eleven-v4-turbo",
                "input": TEXT,
                "voice": "GeOrGe",
                "response_format": "mp3",
                "provider": {"options": {"elevenlabs": {"output_format": "mp3_44100_128"}}},
            },
        )

    def test_openrouter_forced_custom_base_and_public_voice(self):
        dest = self.out.with_suffix(".pcm")
        code = self.invoke(
            TEXT,
            "--provider",
            "openrouter",
            "--voice",
            "Any-未知/ID",
            "--language",
            "zh",
            "--seed",
            "4294967295",
            "--stability",
            "0.5",
            "--similarity",
            "0.75",
            "--output",
            str(dest),
            env={**BOTH, "OPENROUTER_API_BASE": "https://example.org:8443/proxy/v1/"},
            reply=response(PCM, mime="application/octet-stream"),
        )
        self.assertEqual(code, 0)
        path, headers, body = self.request()
        self.assertEqual(self.connection.call_args.args, ("example.org", 8443))
        self.assertEqual(path, "/proxy/v1/audio/speech")
        self.assertNotIn("xi-api-key", headers)
        self.assertEqual(body["voice"], "Any-未知/ID")
        self.assertEqual(body["response_format"], "pcm")
        self.assertEqual(
            body["provider"]["options"]["elevenlabs"],
            {
                "output_format": "pcm_24000",
                "language_code": "zh",
                "seed": 4294967295,
                "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
            },
        )
        self.assertEqual(dest.read_bytes(), PCM)

    def test_dotenv_fallback_and_process_priority(self):
        self.env.write_text(
            "export ELEVENLABS_API_KEY='file-auth' # ignored\nOPENROUTER_API_KEY=router-file\n"
            'OPENROUTER_API_BASE="https://gateway.example/api"\n',
            encoding="utf-8-sig",
        )
        self.assertEqual(self.invoke(TEXT, env={}), 0)
        self.assertEqual(self.request()[1]["xi-api-key"], "file-auth")
        self.assertEqual(self.invoke(TEXT, "--provider", "openrouter", env={}), 0)
        path, headers, _ = self.request()
        self.assertEqual(path, "/api/audio/speech")
        self.assertEqual(headers["Authorization"], "Bearer router-file")
        self.assertEqual(self.invoke(TEXT, env=ROUTER), 0)
        self.assertEqual(self.connection.call_args.args[0], "openrouter.ai")
        self.assertEqual(self.invoke(TEXT, "--provider", "elevenlabs", env=ROUTER), 1)
        self.assertIn("ELEVENLABS_API_KEY", self.stderr)
        self.connection.assert_not_called()

    def test_input_only_with_router_file_key(self):
        source = self.root / "文件.txt"
        source.write_bytes(TEXT.encode("utf-8"))
        self.env.write_text("OPENROUTER_API_KEY=router-file\n", encoding="utf-8")
        self.assertEqual(self.invoke("--input", str(source), env={}), 0)
        path, headers, body = self.request()
        self.assertEqual(path, "/api/v1/audio/speech")
        self.assertEqual(headers["Authorization"], "Bearer router-file")
        self.assertEqual(body["input"], TEXT)
        self.assertEqual(body["voice"], tts.DEFAULT_VOICE)
        self.assertEqual(Path(self.stdout.strip()).read_bytes(), MP3)

    def test_missing_key_or_bad_custom_base(self):
        for env, args in [
            ({}, []),
            (DIRECT, ["--provider", "openrouter"]),
            (ROUTER, ["--provider", "elevenlabs"]),
            *[
                ({**ROUTER, "OPENROUTER_API_BASE": base}, [])
                for base in (
                    "ftp://host",
                    "relative",
                    "https://user:pass@host",
                    "https://host/api?x=1",
                    "http://host:99999",
                )
            ],
        ]:
            with self.subTest(args=args, variables=list(env)):
                self.assertEqual(self.invoke(TEXT, *args, env=env), 1)
                self.connection.assert_not_called()

    def test_invalid_arguments(self):
        source = self.root / "bad.txt"
        source.write_bytes(b"\xff")
        for args in [
            [],
            ["  "],
            [TEXT, "--input", str(source)],
            ["--input", str(source)],
            ["--input", str(self.root / "absent")],
            [TEXT, "--provider", "unknown"],
            [TEXT, "--language", "zh-CN"],
            [TEXT, "--output", "a.wav"],
            [TEXT, "--speed", "1"],
            [TEXT, "--seed", "-1"],
            [TEXT, "--seed", "4294967296"],
            [TEXT, "--similarity", "1.01"],
            [TEXT, "--stability", "-0.1"],
            [TEXT, "--stability", "nan"],
            [TEXT, "--model", "eleven_v4"],
        ]:
            with self.subTest(args=args):
                self.assertEqual(self.invoke(*args), 2)
                self.connection.assert_not_called()

    def test_limits_include_tags(self):
        for env, limit in ((DIRECT, 100_000), (ROUTER, 10_000)):
            text = "[warm]" + "中" * (limit - 6)
            self.assertEqual(self.invoke(text, env=env), 0)
            self.assertEqual(self.invoke(text + "！", env=env), 1)
            self.assertIn(str(limit), self.stderr)
            self.connection.assert_not_called()

    def test_chunked_response(self):
        parts = [FRAME[:1], FRAME[1:] + FRAME * 160, PADDED_FRAME * 30]
        blocks = b"".join(b"%x\r\n" % len(p) + p + b"\r\n" for p in parts) + b"0\r\n\r\n"
        reply = response(blocks, headers={"Transfer-Encoding": "chunked"})
        self.assertEqual(self.invoke(TEXT, "--output", str(self.out), reply=reply), 0)
        self.assertEqual(self.out.read_bytes(), b"".join(parts))

    def test_incomplete_mp3_without_transport_error(self):
        for data in (b"ID3", ID3, FRAME[:4], MP3[:-1], FRAME + b"error"):
            with self.subTest(size=len(data)):
                self.assertEqual(self.invoke(TEXT, reply=response(data)), 1)
                self.assertEqual(list(self.root.iterdir()), [])

    def test_mp3_with_metadata_at_both_ends(self):
        audio = MP3 + b"TAG" + bytes(125)
        self.assertEqual(self.invoke(TEXT, "--output", str(self.out), reply=response(audio)), 0)
        self.assertEqual(self.out.read_bytes(), audio)

    def test_partial_and_invalid_responses(self):
        for reply in [
            response(b""),
            response(b"oops"),
            response(b"{}", mime="application/json"),
            response(b"<html>error</html>", mime="text/html"),
            response(MP3, headers={"Content-Length": "100000"}),
            response(b"5\r\nID3aa\r\n", headers={"Transfer-Encoding": "chunked"}),
        ]:
            self.assertEqual(self.invoke(TEXT, reply=reply), 1)
            self.assertEqual(list(self.root.iterdir()), [])
        for reply in (response(b"abc", mime="audio/pcm"), response(MP3)):
            self.assertEqual(self.invoke(TEXT, "--output", str(self.out.with_suffix(".pcm")), reply=reply), 1)
            self.assertEqual(list(self.root.iterdir()), [])

    def test_official_error_redacts_both_keys_and_never_retries(self):
        body = {
            "detail": {
                "status": "paid_plan_required",
                "message": " ".join(BOTH.values()),
                "request_id": "abc-1",
            }
        }
        reply = response(json.dumps(body).encode(), 402, "application/json")
        self.assertEqual(self.invoke(TEXT, env=BOTH, reply=reply), 1)
        self.request()
        for part in ("HTTP 402", "paid_plan_required", "abc-1", "***"):
            self.assertIn(part, self.stderr)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_pcm_rejects_mislabeled_errors_and_wav(self):
        output = self.out.with_suffix(".pcm")
        raw = b'{"request_id":"abc-1","error":"invalid_voice"}'
        for data in (
            raw,
            b"\xef\xbb\xbf" + raw + b"\n",
            b"<html>Login</html>",
            b'{"error":"' + b"x" * 66000 + b'"}',
            b"RIFF\x00\x00\x00\x00WAVEfmt ",
            PADDED_FRAME * 2,
        ):
            reply = response(data, mime="application/octet-stream")
            self.assertEqual(self.invoke(TEXT, "--output", str(output), reply=reply, env=ROUTER), 1)
            if raw in data:
                self.assertIn("invalid_voice", self.stderr)
                self.assertIn("abc-1", self.stderr)
            self.assertFalse(output.exists())

    def test_pcm_first_sample_is_not_an_mp3_header(self):
        output = self.out.with_suffix(".pcm")
        audio = b"\xff\xff" + PCM
        self.assertEqual(self.invoke(TEXT, "--output", str(output), reply=response(audio)), 0)
        self.assertEqual(output.read_bytes(), audio)

    def test_router_error_and_request_id(self):
        body = {"error": {"code": 400, "message": "provider error", "metadata": {"raw": "voice_not_found"}}}
        reply = response(json.dumps(body).encode(), 400, "application/json", {"X-Request-Id": "req-router"})
        self.assertEqual(self.invoke(TEXT, env=ROUTER, reply=reply), 1)
        self.request()
        for part in ("HTTP 400", "provider error", "voice_not_found", "req-router"):
            self.assertIn(part, self.stderr)

    def test_long_error_redacts_before_truncation(self):
        message = "a" * 475 + DIRECT["ELEVENLABS_API_KEY"] + "b" * 100
        self.assertEqual(self.invoke(TEXT, reply=response(message.encode(), 500, "text/plain")), 1)
        self.assertNotIn("test-eleven", self.stderr)

    def test_timeout_and_redirect(self):
        reply = response(b"", 302, headers={"Location": "https://elsewhere.example/"})
        self.assertEqual(self.invoke(TEXT, env=BOTH, reply=reply), 1)
        self.request()
        self.connection.return_value.getresponse.side_effect = TimeoutError("timeout")
        self.assertEqual(self.invoke(TEXT), 1)
        self.assertIn("timeout", self.stderr)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_existing_target_blocks_request(self):
        self.out.write_bytes(b"keep")
        self.assertEqual(self.invoke(TEXT, "--output", str(self.out)), 1)
        self.connection.assert_not_called()
        self.assertEqual(self.out.read_bytes(), b"keep")

    def test_concurrent_writer_wins(self):
        def competing_writer():
            self.out.write_bytes(b"keep")
            return response()

        self.connection.return_value.getresponse.side_effect = competing_writer
        self.assertEqual(self.invoke(TEXT, "--output", str(self.out)), 1)
        self.assertEqual(self.out.read_bytes(), b"keep")

    def test_copy_fallback_and_partial_copy_cleanup(self):
        with patch.object(os, "link", side_effect=OSError(errno.ENOTSUP, "no links")):
            with patch.object(tts.shutil, "copyfileobj", side_effect=OSError("disk full")):
                self.assertEqual(self.invoke(TEXT), 1)
                self.assertEqual(list(self.root.iterdir()), [])
            self.assertEqual(self.invoke(TEXT), 0)
            output = Path(self.stdout.strip())
            self.assertEqual(output.read_bytes(), MP3)
            if os.name != "nt":
                self.assertEqual(output.stat().st_mode & 0o777, 0o600)


class VoiceCatalogTests(unittest.TestCase):
    def test_catalog_ids_and_links(self):
        seen = set()
        for name, count in (("infinity", 19), ("premade", 21), ("chinese", 20)):
            doc = (ROOT / "references" / f"voices-{name}.md").read_text(encoding="utf-8")
            rows = [line for line in doc.splitlines() if line.startswith("| ")][2:]
            self.assertEqual(len(rows), count)
            for row in rows:
                voice = re.search(r"`([A-Za-z0-9]{20})`", row).group(1)
                self.assertIn(f"?voiceId={voice})", row)
                self.assertNotIn(voice, seen)
                seen.add(voice)
                if "Talia" in row and name == "infinity":
                    self.assertEqual(voice, tts.DEFAULT_VOICE)
        self.assertEqual(len(seen), 60)
        self.assertIn(tts.DEFAULT_VOICE, seen)


if __name__ == "__main__":
    unittest.main()
