import asyncio
import ctypes
import json
import socket
import subprocess
import threading
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional, Set

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from actions import execute_button, send_media_key
from audio_control import AudioController
from system_monitor import SystemMonitor

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "server" / "config.json"
WEB_DIR = BASE_DIR / "web"

sys_mon = SystemMonitor()
audio_ctrl = AudioController()
clients: Set[WebSocket] = set()
extension_clients: Set[WebSocket] = set()

system_state = {
    "volume": 100,
    "brightness": 100,
    "muted": False,
    "mic_muted": False,
    "audio_output": "",
    "_last_steps": 50,
}

media_state = {
    "active": False,
    "playing": False,
    "title": "",
    "artist": "",
    "position": 0.0,
    "duration": 0.0,
    "thumbnail": "",
    "updated_at": time.monotonic(),
}


class BrightnessController:
    def __init__(self):
        self._lock = threading.Lock()
        self._proc: Optional[subprocess.Popen] = None

    def _start_proc(self):
        creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        self._proc = subprocess.Popen(
            [
                "powershell",
                "-NoLogo",
                "-NoProfile",
                "-NonInteractive",
                "-WindowStyle",
                "Hidden",
                "-Command",
                "-",
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            bufsize=1,
            creationflags=creation_flags,
        )
        if self._proc.stdin is not None:
            self._proc.stdin.write(
                "$bMethods = Get-WmiObject -Namespace root/wmi "
                "-Class WmiMonitorBrightnessMethods -ErrorAction SilentlyContinue\n"
            )
            self._proc.stdin.flush()

    def set_brightness(self, percent: int):
        clamped = max(0, min(100, int(percent)))
        cmd = (
            "if (-not $bMethods) { "
            "$bMethods = Get-WmiObject -Namespace root/wmi "
            "-Class WmiMonitorBrightnessMethods -ErrorAction SilentlyContinue }; "
            f"if ($bMethods) {{ $bMethods | ForEach-Object {{ $_.WmiSetBrightness(1, {clamped}) }} }}\n"
        )
        with self._lock:
            for _ in range(2):
                try:
                    if (
                        self._proc is None
                        or self._proc.poll() is not None
                        or self._proc.stdin is None
                    ):
                        self._start_proc()
                    if self._proc is not None and self._proc.stdin is not None:
                        self._proc.stdin.write(cmd)
                        self._proc.stdin.flush()
                    return
                except Exception:
                    self.close()

    def close(self):
        if self._proc is not None:
            try:
                if self._proc.stdin is not None:
                    self._proc.stdin.close()
                self._proc.terminate()
            except Exception:
                pass
            finally:
                self._proc = None


brightness_ctrl = BrightnessController()
brightness_event: Optional[asyncio.Event] = None
volume_event: Optional[asyncio.Event] = None
target_brightness: Optional[int] = None
target_volume: Optional[int] = None


def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def find_button(
    cfg: dict,
    btn_id: Optional[str],
    page_id: Optional[str] = None,
) -> Optional[dict]:
    if not btn_id:
        return None

    pages = cfg.get("pages")
    if isinstance(pages, list):
        if page_id:
            for page in pages:
                if page.get("id") == page_id:
                    for b in page.get("buttons", []):
                        if b.get("id") == btn_id:
                            return b
        for page in pages:
            for b in page.get("buttons", []):
                if b.get("id") == btn_id:
                    return b

    for b in cfg.get("buttons", []):
        if b.get("id") == btn_id:
            return b
    return None


def get_local_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


def get_current_media_snapshot() -> dict:
    snap = dict(media_state)
    pos = float(snap.get("position") or 0.0)
    dur = float(snap.get("duration") or 0.0)
    if snap.get("playing"):
        elapsed = max(0.0, time.monotonic() - float(snap.get("updated_at") or time.monotonic()))
        pos += elapsed
    if dur > 0:
        pos = min(pos, dur)
    snap["position"] = round(max(0.0, pos), 2)
    snap["duration"] = round(max(0.0, dur), 2)
    snap.pop("updated_at", None)
    return snap


def reset_media_state():
    media_state.update({
        "active": False,
        "playing": False,
        "title": "",
        "artist": "",
        "position": 0.0,
        "duration": 0.0,
        "thumbnail": "",
        "updated_at": time.monotonic(),
    })


def update_media_from_payload(raw_data: dict):
    if not isinstance(raw_data, dict):
        return

    if isinstance(raw_data.get("data"), dict):
        payload = raw_data["data"]
    elif isinstance(raw_data.get("media"), dict):
        payload = raw_data["media"]
    else:
        payload = raw_data

    if not isinstance(payload, dict):
        return

    current = get_current_media_snapshot()

    title = payload.get("title")
    if title is None:
        title = payload.get("track") or payload.get("name") or current.get("title", "")

    artist = payload.get("artist")
    if artist is None:
        artist = (
            payload.get("channel")
            or payload.get("author")
            or payload.get("subtitle")
            or current.get("artist", "")
        )

    thumb = (
        payload.get("thumbnail")
        or payload.get("thumbnail_url")
        or payload.get("artwork")
        or payload.get("cover")
        or payload.get("art")
        or payload.get("image")
        or ""
    )
    video_id = str(payload.get("video_id") or "").strip()
    if not thumb and video_id:
        thumb = f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"
    if not thumb:
        thumb = current.get("thumbnail", "")

    if "playing" in payload:
        playing = bool(payload.get("playing"))
    elif "isPlaying" in payload:
        playing = bool(payload.get("isPlaying"))
    elif "paused" in payload:
        playing = not bool(payload.get("paused"))
    else:
        playing = bool(current.get("playing", False))

    pos_raw = payload.get("position")
    if pos_raw is None:
        pos_raw = payload.get("currentTime", current.get("position", 0.0))

    dur_raw = payload.get("duration")
    if dur_raw is None:
        dur_raw = payload.get("totalTime", current.get("duration", 0.0))

    try:
        position = max(0.0, float(pos_raw or 0.0))
    except (TypeError, ValueError):
        position = 0.0

    try:
        duration = max(0.0, float(dur_raw or 0.0))
    except (TypeError, ValueError):
        duration = 0.0

    active = (
        bool(payload.get("active", True))
        if "active" in payload
        else bool(title or playing or duration > 0)
    )

    media_state.update({
        "active": active,
        "playing": playing,
        "title": str(title or ""),
        "artist": str(artist or ""),
        "position": position,
        "duration": duration,
        "thumbnail": str(thumb or ""),
        "updated_at": time.monotonic(),
    })


def set_windows_volume(percent: int):
    clamped = max(0, min(100, int(percent)))
    system_state["volume"] = clamped
    prev_steps = int(system_state.get("_last_steps", 50))
    new_steps = int(round(clamped / 2))
    system_state["_last_steps"] = new_steps
    diff = new_steps - prev_steps
    vk = 0xAF if diff > 0 else 0xAE
    for _ in range(min(abs(diff), 50)):
        ctypes.windll.user32.keybd_event(vk, 0, 0, 0)
        ctypes.windll.user32.keybd_event(vk, 0, 0x0002, 0)


async def sync_live_audio_state():
    mic_muted, out_dev = await asyncio.to_thread(audio_ctrl.get_live_status)
    if mic_muted is not None:
        system_state["mic_muted"] = mic_muted
    if out_dev is not None:
        system_state["audio_output"] = str(out_dev.get("name") or "")


async def broadcast(payload: dict):
    stale = []
    for ws in list(clients):
        try:
            await ws.send_json(payload)
        except Exception:
            stale.append(ws)
    for ws in stale:
        clients.discard(ws)


async def send_to_extension(payload: dict):
    stale = []
    for ext_ws in list(extension_clients):
        try:
            await ext_ws.send_json(payload)
        except Exception:
            stale.append(ext_ws)
    for ext_ws in stale:
        extension_clients.discard(ext_ws)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global brightness_event, volume_event
    brightness_event = asyncio.Event()
    volume_event = asyncio.Event()
    await sync_live_audio_state()

    async def telemetry_worker():
        while True:
            await asyncio.sleep(1.5)
            if clients:
                metrics = await asyncio.to_thread(sys_mon.get_metrics)
                await sync_live_audio_state()
                await broadcast({
                    "type": "sys_stats",
                    "metrics": metrics,
                    "state": system_state,
                    "media": get_current_media_snapshot(),
                })

    async def brightness_worker():
        last_applied = None
        while True:
            assert brightness_event is not None
            await brightness_event.wait()
            brightness_event.clear()
            val = target_brightness
            if val is not None and val != last_applied:
                last_applied = val
                await asyncio.to_thread(brightness_ctrl.set_brightness, val)
                await broadcast({"type": "state", "state": system_state})

    async def volume_worker():
        last_applied = None
        while True:
            assert volume_event is not None
            await volume_event.wait()
            volume_event.clear()
            val = target_volume
            if val is not None and val != last_applied:
                last_applied = val
                await asyncio.to_thread(set_windows_volume, val)
                await broadcast({"type": "state", "state": system_state})

    tasks = [
        asyncio.create_task(telemetry_worker()),
        asyncio.create_task(brightness_worker()),
        asyncio.create_task(volume_worker()),
    ]
    try:
        yield
    finally:
        for t in tasks:
            t.cancel()
        brightness_ctrl.close()


app = FastAPI(title="OpenDeck", lifespan=lifespan)


@app.middleware("http")
async def no_cache_middleware(request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return response


@app.get("/")
async def index():
    return FileResponse(WEB_DIR / "index.html")


@app.get("/api/status")
async def api_status():
    await sync_live_audio_state()
    return JSONResponse({
        "status": "ok",
        "ip": get_local_ip(),
        "state": system_state,
        "media": get_current_media_snapshot(),
    })


@app.get("/api/audio-devices")
async def api_audio_devices():
    devices = await asyncio.to_thread(audio_ctrl.get_playback_devices)
    return JSONResponse({"devices": devices})


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    global target_brightness, target_volume
    await ws.accept()
    clients.add(ws)
    try:
        await sync_live_audio_state()
        cfg = load_config()
        await ws.send_json({
            "type": "init",
            "config": cfg,
            "state": system_state,
            "media": get_current_media_snapshot(),
            "metrics": sys_mon.get_metrics(),
        })

        while True:
            raw = await ws.receive_text()
            data = json.loads(raw)
            msg_type = data.get("type")

            if msg_type == "press":
                btn_id = data.get("id")
                page_id = data.get("page_id")
                cfg = load_config()
                btn = find_button(cfg, btn_id, page_id)
                if btn:
                    btn_type = btn.get("type")
                    if btn_type == "mic_mute":
                        if not audio_ctrl.available:
                            msg = "pycaw kurulu değil (pip install pycaw)"
                        else:
                            new_muted = await asyncio.to_thread(audio_ctrl.toggle_mic_mute)
                            if new_muted is None:
                                msg = "Aktif mikrofon bulunamadı"
                            else:
                                system_state["mic_muted"] = new_muted
                                msg = "Mikrofon Kapatıldı" if new_muted else "Mikrofon Açıldı"
                        await broadcast({"type": "state", "state": system_state, "toast": msg})
                    elif btn_type == "audio_output_cycle":
                        if not audio_ctrl.available:
                            msg = "pycaw kurulu değil (pip install pycaw)"
                        else:
                            preferred = btn.get("devices")
                            if not isinstance(preferred, list):
                                preferred = None
                            result = await asyncio.to_thread(
                                audio_ctrl.cycle_playback_device, preferred
                            )
                            if result is None:
                                msg = "Ses çıkışı değiştirilemedi"
                            elif not result.get("changed"):
                                system_state["audio_output"] = str(result.get("name") or "")
                                msg = f"Tek aktif çıkış: {result['name']}"
                            else:
                                system_state["audio_output"] = str(result.get("name") or "")
                                msg = f"Ses Çıkışı: {result['name']}"
                        await broadcast({"type": "state", "state": system_state, "toast": msg})
                    else:
                        if btn_type == "mute_toggle":
                            system_state["muted"] = not system_state["muted"]
                        msg = await asyncio.to_thread(execute_button, btn)
                        await broadcast({"type": "state", "state": system_state, "toast": msg})

            elif msg_type == "media_control":
                action = str(data.get("action", "")).lower()
                if extension_clients and media_state.get("active"):
                    await send_to_extension({"type": "cmd", "action": action})
                else:
                    await asyncio.to_thread(send_media_key, action)
                    if action == "playpause":
                        media_state["playing"] = not bool(media_state.get("playing", False))
                        media_state["active"] = True
                    elif action in ("nexttrack", "prevtrack"):
                        media_state["position"] = 0.0
                        media_state["active"] = True
                    media_state["updated_at"] = time.monotonic()
                    await broadcast({"type": "media", "media": get_current_media_snapshot()})

            elif msg_type == "media_seek":
                pos = max(0.0, float(data.get("position", 0.0)))
                dur = float(media_state.get("duration") or 0.0)
                if dur > 0:
                    pos = min(pos, dur)
                media_state["position"] = pos
                media_state["updated_at"] = time.monotonic()
                if extension_clients:
                    await send_to_extension({"type": "cmd", "action": "seek", "position": pos})
                await broadcast({"type": "media", "media": get_current_media_snapshot()})

            elif msg_type == "set_volume":
                val = max(0, min(100, int(data.get("value", 100))))
                system_state["volume"] = val
                target_volume = val
                if volume_event is not None:
                    volume_event.set()

            elif msg_type == "set_brightness":
                val = max(0, min(100, int(data.get("value", 100))))
                system_state["brightness"] = val
                target_brightness = val
                if brightness_event is not None:
                    brightness_event.set()

            elif msg_type == "get_processes":
                procs = await asyncio.to_thread(sys_mon.get_processes, 40)
                await ws.send_json({"type": "processes", "processes": procs})

            elif msg_type == "kill_process":
                pid = data.get("pid")
                res = await asyncio.to_thread(sys_mon.kill_process, pid)
                procs = await asyncio.to_thread(sys_mon.get_processes, 40)
                await broadcast({
                    "type": "processes",
                    "processes": procs,
                    "kill_result": res,
                })

            elif msg_type == "sync":
                await sync_live_audio_state()
                await ws.send_json({
                    "type": "init",
                    "config": load_config(),
                    "state": system_state,
                    "media": get_current_media_snapshot(),
                    "metrics": sys_mon.get_metrics(),
                })

    except WebSocketDisconnect:
        pass
    finally:
        clients.discard(ws)


@app.websocket("/ws/extension")
async def extension_websocket(ws: WebSocket):
    await ws.accept()
    extension_clients.add(ws)
    try:
        while True:
            raw = await ws.receive_text()
            data = json.loads(raw)
            if not isinstance(data, dict):
                continue
            if data.get("type") == "yt_closed":
                reset_media_state()
                await broadcast({"type": "media", "media": get_current_media_snapshot()})
            else:
                update_media_from_payload(data)
                await broadcast({"type": "media", "media": get_current_media_snapshot()})
    except WebSocketDisconnect:
        pass
    finally:
        extension_clients.discard(ws)


if (WEB_DIR / "icons").exists():
    app.mount("/static/icons", StaticFiles(directory=str(WEB_DIR / "icons")), name="icons")
app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="web")


def print_banner(ip: str):
    url = f"http://{ip}:8000"
    print("\n================================================")
    print("  OpenDeck Sunucusu Baslatildi!")
    print(f"  Tablet Baglanti Adresi : {url}")
    print("================================================\n")


if __name__ == "__main__":
    import uvicorn

    ip = get_local_ip()
    print_banner(ip)
    uvicorn.run("main:app", host="0.0.0.0", port=8000, app_dir=str(BASE_DIR / "server"), reload=False)