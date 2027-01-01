#!/usr/bin/env python3
"""Local Linux companion for WuYan-JH/Wonder-Lantern-Z-fc v2.8."""

import hashlib
import json
import os
import re
import secrets
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

BASE = Path(__file__).resolve().parent
TEST = "--test" in sys.argv
OUT = (
    Path(tempfile.mkdtemp(prefix="zfc-test-"))
    if TEST
    else Path.home() / "Wonder-Zfc-Exports"
)
OUT.mkdir(exist_ok=True)
PREFS = (OUT if TEST else Path.home() / ".config/wonder-zfc") / "preferences.json"
PREFS.parent.mkdir(parents=True, exist_ok=True)


def preferences():
    try:
        return json.loads(PREFS.read_text())
    except (OSError, ValueError):
        return {}


TOKEN = secrets.token_urlsafe(32)
roots = {}
lock = threading.Lock()
last = time.monotonic()
limit = 64 * 1024**2 + 1024


def identity(path):
    st = path.stat()
    return st.st_dev, st.st_ino


def allow(path):
    p = path.resolve(strict=True)
    roots[str(p)] = identity(p)
    return str(p)


allow(OUT)


def drives():
    if TEST:
        return []
    result = []
    info = json.loads(
        subprocess.check_output(["lsblk", "-J", "-l", "-o", "MOUNTPOINT,LABEL,RM,RO"])
    )
    for vol in info["blockdevices"]:
        name = vol["mountpoint"]
        if (
            not name
            or not vol["rm"]
            or vol["ro"]
            or not name.startswith(("/media/", "/run/media/", "/mnt/"))
        ):
            continue
        p = Path(name)
        if not p.is_dir() or not os.access(p, os.W_OK):
            continue
        result.append(
            {
                "path": allow(p),
                "label": vol["label"] or p.name,
                "hasCamera": (p / "DCIM").is_dir(),
            }
        )
    return result


def root(name):
    p = Path(name)
    if (
        name not in roots
        or not p.is_dir()
        or p.resolve() != p
        or identity(p) != roots[name]
    ):
        raise ValueError("目录不可用，或存储卡已更换。请刷新并重新选择。")
    return p


def target(folder, rel):
    if not re.fullmatch(
        r"(?:(?:ZFC|Z30)/LUT/LUT(?:0[1-9]|1[0-6])\.YF4|SHUTTER(?:/[1-4])?\.WAV)", rel
    ):
        raise ValueError("无效的槽位")
    p = folder / rel
    if p.resolve() != p or p.is_symlink() or (p.exists() and not p.is_file()):
        raise ValueError("路径包含链接或不是普通文件")
    return p


def version(p):
    if not p.exists():
        return ""
    st = p.stat()
    return f"{st.st_ino}-{st.st_mtime_ns}-{st.st_size}"


def scan(folder, cam):
    lut, snd = {}, {}
    for i in range(1, 17):
        p = target(folder, f"{cam}/LUT/LUT{i:02}.YF4")
        if not p.exists():
            continue
        with p.open("rb") as f:
            h = f.read(128)
        size = p.stat().st_size
        mode = (
            {0: "1K", 20: "20M", 64: "64M"}.get(size >> 20, "?")
            if h.startswith(b"ZYF4")
            else "?"
        )
        lut[i] = {
            "title": h[48:80].split(b"\0")[0].decode("ascii", "replace"),
            "mode": mode,
            "size": size,
        }
    for i in range(5):
        if target(folder, f"SHUTTER/{i}.WAV" if i else "SHUTTER.WAV").exists():
            snd[i or "root"] = True
    return {"lutSlots": lut, "sndSlots": snd}


def validate(p, data):
    if p.suffix == ".WAV":
        if not (
            44 < len(data) <= 17324
            and len(data) % 2 == 0
            and data[:4] == b"RIFF"
            and data[8:16] == b"WAVEfmt "
            and data[36:40] == b"data"
            and struct.unpack_from("<IHHIIHH", data, 16)
            == (16, 1, 1, 8000, 16000, 2, 16)
            and int.from_bytes(data[40:44], "little") == len(data) - 44
        ):
            raise ValueError("WAV 格式不符")
        return
    if len(data) < 1024 or data[:4] != b"ZYF4" or data[96:100] != b"MP01":
        raise ValueError("YF4 文件头不符")
    v, h, n = struct.unpack_from("<III", data, 4)
    if n == 0 and h == 512 and v == 1 and len(data) == 1024:
        payload = data[96:504] + (data[512:912] if data[100] & 8 else b"")
    elif (
        h in (512, 1024)
        and (v, n) in [(2, 20 << 20), (1, 64 << 20)]
        and len(data) == h + n
    ):
        payload = memoryview(data)[h:]
    else:
        raise ValueError("YF4 长度或版本错误")
    if hashlib.sha256(payload).digest() != data[16:48]:
        raise ValueError("YF4 校验失败")


def write(name, rel, previous, data):
    with lock:
        p = target(root(name), rel)
        validate(p, data)
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.parent.stat().st_dev != roots[name][0]:
            raise ValueError("目标设备已变更")
        with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as f:
            tmp = Path(f.name)
            try:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
                if tmp.read_bytes() != data:
                    raise OSError("写入后校验失败")
                if version(target(root(name), rel)) != previous:
                    raise ValueError("目标已变化，请重试")
                os.replace(tmp, p)
            finally:
                tmp.unlink(missing_ok=True)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, data, status=200, mime="application/json"):
        if isinstance(data, dict):
            data = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob: data:; frame-ancestors 'none'; object-src 'none'; base-uri 'none'",
        )
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def body(self):
        n = int(self.headers.get("Content-Length", 0))
        if not 0 < n <= limit:
            raise ValueError("文件为空或过大")
        data = self.rfile.read(n)
        if len(data) != n:
            raise OSError("传输未完成")
        return data

    def handle_api(self):
        global last
        url = urlsplit(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query, keep_blank_values=True).items()}
        path = url.path
        if (
            self.headers.get("Host") != host
            or self.headers.get("Origin", origin) != origin
        ):
            return self.send_error(403)
        if self.headers.get("Sec-Fetch-Site", "none") not in ("same-origin", "none"):
            return self.send_error(403)
        if path == "/":
            return self.reply(
                (BASE / "index.html").read_bytes(), 200, "text/html; charset=utf-8"
            )
        if path == "/api/info":
            return self.reply(
                {
                    "native": True,
                    "prefs": preferences(),
                    "token": TOKEN,
                    "defaultDir": str(OUT.resolve()),
                }
            )
        auth = q.get("t") if path == "/api/shutdown" else self.headers.get("X-WL-Token")
        if auth != TOKEN:
            return self.send_error(403)
        last = time.monotonic()
        if path == "/api/drives":
            return self.reply({"drives": drives()})
        if path == "/api/scan":
            return self.reply(scan(root(q["root"]), q["cam"]))
        if path == "/api/exists":
            return self.reply({"version": version(target(root(q["root"]), q["rel"]))})
        if self.command != "POST":
            return self.send_error(405)
        if path == "/api/prefs":
            prefs = json.loads(self.body())
            choices = {
                "lang": ["en", "zh"],
                "cam": ["ZFC", "Z30"],
                "theme": ["dark", "light"],
                "exportMode": ["isp", "nu20", "full64"],
            }
            if any(prefs.get(k) not in v for k, v in choices.items()):
                raise ValueError("Invalid preferences")
            with lock:
                with tempfile.NamedTemporaryFile(
                    dir=PREFS.parent, mode="w", delete=False
                ) as f:
                    json.dump({k: prefs[k] for k in choices}, f)
                os.replace(f.name, PREFS)
        elif path == "/api/pick_folder":
            res = subprocess.run(
                [
                    "zenity",
                    "--file-selection",
                    "--directory",
                    "--title=选择本地输出目录或 SD 卡根目录",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            return self.reply(
                {
                    "path": allow(Path(res.stdout.rstrip("\n")))
                    if not res.returncode
                    else ""
                }
            )
        elif path == "/api/open_folder":
            subprocess.Popen(["xdg-open", str(root(q["path"]))])
        elif path == "/api/write":
            write(q["root"], q["rel"], q["version"], self.body())
        elif path == "/api/audio":
            with tempfile.TemporaryDirectory() as d:
                src = Path(d) / "source"
                src.write_bytes(self.body())
                out = Path(d) / "clip.wav"
                subprocess.run(
                    [
                        "ffmpeg",
                        "-nostdin",
                        "-v",
                        "error",
                        "-protocol_whitelist",
                        "file",
                        "-format_whitelist",
                        "mov,mp3,wav,flac,ogg,aac,matroska,webm",
                        "-i",
                        str(src),
                        "-vn",
                        "-t",
                        "600",
                        "-ar",
                        "44100",
                        "-ac",
                        "1",
                        str(out),
                    ],
                    check=True,
                    timeout=35,
                )
                return self.reply(out.read_bytes(), 200, "audio/wav")
        elif path == "/api/shutdown":
            last -= 590
        elif path != "/api/ping":
            return self.send_error(404)
        self.reply({"ok": True})

    def do_GET(self):
        try:
            self.handle_api()
        except (ConnectionError, BrokenPipeError):
            pass
        except (
            ValueError,
            OSError,
            KeyError,
            TypeError,
            subprocess.SubprocessError,
        ) as e:
            self.reply(str(e).encode(), 400, "text/plain; charset=utf-8")

    do_POST = do_GET


if __name__ == "__main__":
    if not (BASE / "index.html").is_file():
        sys.exit("Run ./install.sh or python3 prepare.py first.")
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    host = "127.0.0.1:" + str(server.server_port)
    origin = "http://" + host
    print(origin, OUT, flush=True)
    if not TEST:
        browser = next(
            (
                shutil.which(b)
                for b in ["google-chrome", "chromium", "chromium-browser"]
                if shutil.which(b)
            ),
            None,
        )
        if browser:
            subprocess.Popen(
                [
                    browser,
                    "--app=" + origin,
                    "--window-size=1320,860",
                    "--class=WonderZfc",
                    "--no-first-run",
                    "--user-data-dir="
                    + str(Path.home() / ".local/share/wonder-zfc/profile"),
                ]
            )
        else:
            webbrowser.open(origin)
    server.timeout = 1
    while time.monotonic() - last < 600 or lock.locked():
        server.handle_request()
    server.server_close()
