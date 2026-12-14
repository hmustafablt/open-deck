import asyncio
import base64
import ctypes
from datetime import datetime, timezone
import hashlib
import json
import re
import struct
import threading
import time
import urllib.parse
import urllib.request

try:
    from winrt.windows.media.control import (
        GlobalSystemMediaTransportControlsSessionManager as MediaManager,
        GlobalSystemMediaTransportControlsSessionPlaybackStatus as PlaybackStatus,
    )
    from winrt.windows.storage.streams import Buffer, DataReader, InputStreamOptions
    WINRT_AVAILABLE = True
except ImportError:
    WINRT_AVAILABLE = False

import pyautogui

EMPTY_MEDIA = {
    "active": False,
    "title": "Şu an çalan yok",
    "artist": "YouTube, Spotify vb.",
    "playing": False,
    "thumbnail": None,
    "thumb_hash": "",
    "position": 0.0,
    "duration": 0.0,
    "position_ts": 0.0,
    "source": "none",
}

HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
    "Cookie": "SOCS=CAI",
}

BROWSER_HINTS = ("chrome", "msedge", "edge", "firefox", "opera", "brave", "vivaldi")

_lock = threading.Lock()
_cached_media = dict(EMPTY_MEDIA)
_media_version = 0
_monitor_started = False
_worker_loop = None
_cached_manager = None
_wake_event = None

_hd_cache: dict[tuple[str, str], tuple[str | None, str, tuple[int, int]]] = {}
_ext_thumb_cache: dict[str, tuple[str | None, str, tuple[int, int]]] = {}
_ext_active = False
_ext_playing = False
_ext_last_seen = 0.0


def is_extension_active() -> bool:
    with _lock:
        return _ext_active and (time.time() - _ext_last_seen < 6.0)


def get_cached_media() -> dict:
    with _lock:
        data = dict(_cached_media)
    if data.get("playing") and data.get("position_ts"):
        elapsed = max(0.0, time.time() - data["position_ts"])
        pos = data.get("position", 0.0) + elapsed
        dur = data.get("duration", 0.0)
        if dur > 0:
            pos = min(pos, dur)
        data["position"] = round(pos, 2)
        data["position_ts"] = time.time()
    return data


def get_version() -> int:
    with _lock:
        return _media_version


def _timespan_to_sec(ts) -> float:
    if ts is None:
        return 0.0
    if hasattr(ts, "total_seconds"):
        return max(0.0, float(ts.total_seconds()))
    if hasattr(ts, "duration"):
        return max(0.0, float(ts.duration) / 10_000_000.0)
    return 0.0


def _get_session_timeline(session, playing: bool) -> tuple[float, float, float]:
    now_ts = time.time()
    try:
        tl = session.get_timeline_properties()
        if not tl:
            return 0.0, 0.0, now_ts
        start = _timespan_to_sec(tl.start_time)
        end = _timespan_to_sec(tl.end_time)
        duration = max(0.0, end - start)
        pos = max(0.0, _timespan_to_sec(tl.position) - start)

        if playing and tl.last_updated_time is not None:
            lut = tl.last_updated_time
            if getattr(lut, "year", 0) > 2000:
                if lut.tzinfo is None:
                    lut = lut.replace(tzinfo=timezone.utc)
                elapsed = (datetime.now(timezone.utc) - lut).total_seconds()
                if 0.0 <= elapsed < 3600.0:
                    pos += elapsed

        if duration > 0:
            pos = min(pos, duration)
        return round(max(0.0, pos), 2), round(duration, 2), now_ts
    except Exception:
        return 0.0, 0.0, now_ts


def _detect_mime(raw: bytes, content_type: str = "") -> str:
    if content_type.startswith("image/"):
        return content_type
    if raw.startswith(b"\x89PNG"):
        return "image/png"
    if raw.startswith(b"RIFF") and raw[8:12] == b"WEBP":
        return "image/webp"
    if raw.startswith(b"BM"):
        return "image/bmp"
    return "image/jpeg"


def _get_image_dimensions(raw: bytes) -> tuple[int, int]:
    try:
        if raw.startswith(b"\x89PNG\r\n\x1a\n") and len(raw) >= 24:
            return struct.unpack(">II", raw[16:24])

        if raw.startswith(b"\xff\xd8"):
            i = 2
            n = len(raw)
            while i < n - 9:
                if raw[i] != 0xFF:
                    i += 1
                    continue
                while i < n and raw[i] == 0xFF:
                    i += 1
                if i >= n:
                    break
                marker = raw[i]
                i += 1
                if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                    continue
                if i + 2 > n:
                    break
                seg_len = struct.unpack(">H", raw[i:i + 2])[0]
                if seg_len < 2:
                    break
                if marker in (0xC0, 0xC1, 0xC2, 0xC3) and i + 7 <= n:
                    h, w = struct.unpack(">HH", raw[i + 3:i + 7])
                    return w, h
                i += seg_len

        if raw.startswith(b"RIFF") and len(raw) >= 30 and raw[8:12] == b"WEBP":
            chunk = raw[12:16]
            if chunk == b"VP8X":
                w = 1 + int.from_bytes(raw[24:27], "little")
                h = 1 + int.from_bytes(raw[27:30], "little")
                return w, h
            if chunk == b"VP8 " and raw[23:26] == b"\x9d\x01\x2a":
                w = struct.unpack("<H", raw[26:28])[0] & 0x3FFF
                h = struct.unpack("<H", raw[28:30])[0] & 0x3FFF
                return w, h
            if chunk == b"VP8L":
                bits = struct.unpack("<I", raw[21:25])[0]
                w = (bits & 0x3FFF) + 1
                h = ((bits >> 14) & 0x3FFF) + 1
                return w, h
    except Exception:
        pass
    return 0, 0


def _to_data_url(raw: bytes, content_type: str = "") -> tuple[str, str]:
    mime = _detect_mime(raw, content_type)
    thumb_hash = hashlib.md5(raw).hexdigest()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}", thumb_hash


def _http_get(url: str, timeout: float = 4.0) -> bytes | None:
    try:
        req = urllib.request.Request(url, headers=HTTP_HEADERS)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 200:
                return resp.read()
    except Exception:
        return None
    return None


def _fetch_by_video_id(video_id: str) -> tuple[str | None, str, tuple[int, int]]:
    candidates = [
        f"https://i.ytimg.com/vi/{video_id}/maxresdefault.jpg",
        f"https://i.ytimg.com/vi/{video_id}/hq720.jpg",
        f"https://i.ytimg.com/vi/{video_id}/sddefault.jpg",
        f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg",
    ]
    for url in candidates:
        raw = _http_get(url, timeout=3.5)
        if not raw or len(raw) < 4000:
            continue
        w, h = _get_image_dimensions(raw)
        if w >= 480:
            data_url, t_hash = _to_data_url(raw, "image/jpeg")
            return data_url, t_hash, (w, h)
    return None, "", (0, 0)


def _fetch_direct_image(url: str) -> tuple[str | None, str, tuple[int, int]]:
    raw = _http_get(url, timeout=3.5)
    if not raw or len(raw) < 2000:
        return None, "", (0, 0)
    w, h = _get_image_dimensions(raw)
    data_url, t_hash = _to_data_url(raw)
    return data_url, t_hash, (w, h)


def _fetch_youtube_hd(title: str, artist: str) -> tuple[str | None, str, tuple[int, int]]:
    clean_title = re.sub(r"\s*-\s*YouTube$", "", title, flags=re.IGNORECASE).strip()
    clean_artist = re.sub(r"\s*-\s*Topic$", "", artist, flags=re.IGNORECASE).strip()
    query = f"{clean_title} {clean_artist}".strip()
    if not query:
        return None, "", (0, 0)

    search_url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(query)
    html_bytes = _http_get(search_url, timeout=4.5)
    if not html_bytes:
        return None, "", (0, 0)

    html = html_bytes.decode("utf-8", errors="ignore")
    match = re.search(r'"videoRenderer":\{"videoId":"([a-zA-Z0-9_-]{11})"', html)
    if not match:
        match = re.search(r'"videoId":"([a-zA-Z0-9_-]{11})"', html)
    if not match:
        return None, "", (0, 0)

    return _fetch_by_video_id(match.group(1))


def _fetch_itunes_hd(title: str, artist: str) -> tuple[str | None, str, tuple[int, int]]:
    query = f"{title} {artist}".strip()
    if not query:
        return None, "", (0, 0)

    url = (
        "https://itunes.apple.com/search?entity=song&limit=1&term="
        + urllib.parse.quote_plus(query)
    )
    raw_json = _http_get(url, timeout=4.0)
    if not raw_json:
        return None, "", (0, 0)

    try:
        data = json.loads(raw_json.decode("utf-8", errors="ignore"))
        results = data.get("results") or []
        if not results:
            return None, "", (0, 0)
        art_url = results[0].get("artworkUrl100", "")
        if not art_url:
            return None, "", (0, 0)
        hd_url = re.sub(r"\d+x\d+bb", "600x600bb", art_url)
        raw = _http_get(hd_url, timeout=3.5)
        if raw and len(raw) > 4000:
            w, h = _get_image_dimensions(raw)
            data_url, t_hash = _to_data_url(raw, "image/jpeg")
            return data_url, t_hash, (w, h)
    except Exception:
        pass
    return None, "", (0, 0)


def _fetch_hd_thumbnail(title: str, artist: str, source_app: str) -> tuple[str | None, str, tuple[int, int]]:
    app_l = (source_app or "").lower()
    is_music_app = any(k in app_l for k in ("spotify", "applemusic", "tidal", "deezer"))

    if is_music_app:
        res = _fetch_itunes_hd(title, artist)
        if res[0]:
            return res
        return _fetch_youtube_hd(title, artist)

    res = _fetch_youtube_hd(title, artist)
    if res[0]:
        return res
    return _fetch_itunes_hd(title, artist)


def _fetch_extension_thumbnail(video_id: str | None, thumb_url: str, title: str, artist: str) -> tuple[str | None, str, tuple[int, int]]:
    if video_id:
        res = _fetch_by_video_id(video_id)
        if res[0]:
            return res
    if thumb_url:
        res = _fetch_direct_image(thumb_url)
        if res[0]:
            return res
    return _fetch_youtube_hd(title, artist)


def _update_cache(info: dict, note: str = "", force_broadcast: bool = False):
    global _cached_media, _media_version
    with _lock:
        old_sig = (
            _cached_media.get("active"),
            _cached_media.get("title"),
            _cached_media.get("artist"),
            _cached_media.get("playing"),
            _cached_media.get("thumb_hash"),
            round(_cached_media.get("duration", 0.0)),
            _cached_media.get("source"),
        )
        new_sig = (
            info.get("active"),
            info.get("title"),
            info.get("artist"),
            info.get("playing"),
            info.get("thumb_hash"),
            round(info.get("duration", 0.0)),
            info.get("source"),
        )

        jumped = False
        if new_sig == old_sig and info.get("active"):
            prev_pos = _cached_media.get("position", 0.0)
            prev_ts = _cached_media.get("position_ts", 0.0)
            cur_pos = info.get("position", 0.0)
            cur_ts = info.get("position_ts", time.time())
            if info.get("playing") and prev_ts:
                expected = prev_pos + max(0.0, cur_ts - prev_ts)
                if abs(cur_pos - expected) > 1.8:
                    jumped = True
            elif abs(cur_pos - prev_pos) > 1.2:
                jumped = True

        if force_broadcast or new_sig != old_sig or jumped:
            _cached_media = dict(info)
            _media_version += 1
            if new_sig != old_sig:
                durum = "Caliyor" if info.get("playing") else ("Duraklatildi" if info.get("active") else "Yok")
                kaynak = "Eklenti" if info.get("source") == "extension" else "Windows"
                ek = f" | {note}" if note else ""
                print(f"[Medya/{kaynak}] {durum} | {info.get('title')} - {info.get('artist')}{ek}", flush=True)


async def update_from_extension(data: dict, force: bool = False):
    """Chrome/Edge eklentisinden gelen canlı YouTube verisini işler."""
    global _ext_active, _ext_playing, _ext_last_seen

    if not data or not data.get("active"):
        clear_extension()
        return

    title = (data.get("title") or "").strip() or "YouTube"
    artist = (data.get("artist") or "").strip() or "YouTube"
    playing = bool(data.get("playing"))
    position = max(0.0, float(data.get("position") or 0.0))
    duration = max(0.0, float(data.get("duration") or 0.0))
    video_id = data.get("video_id") or None
    thumb_url = (data.get("thumbnail_url") or "").strip()

    with _lock:
        _ext_active = True
        _ext_playing = playing
        _ext_last_seen = time.time()

    cache_key = video_id or thumb_url or f"{title}|{artist}"
    cached = _ext_thumb_cache.get(cache_key)

    if cached is not None:
        thumb, t_hash, dims = cached
        _update_cache({
            "active": True,
            "title": title,
            "artist": artist,
            "playing": playing,
            "thumbnail": thumb,
            "thumb_hash": t_hash,
            "position": round(position, 2),
            "duration": round(duration, 2),
            "position_ts": time.time(),
            "source": "extension",
        }, note=f"HD {dims[0]}x{dims[1]}" if dims[0] else "", force_broadcast=force)
        return

    # Önce kapağı çekmeden süre ve başlığı gecikmesiz yansıt
    _update_cache({
        "active": True,
        "title": title,
        "artist": artist,
        "playing": playing,
        "thumbnail": None,
        "thumb_hash": "",
        "position": round(position, 2),
        "duration": round(duration, 2),
        "position_ts": time.time(),
        "source": "extension",
    }, force_broadcast=force)

    thumb, t_hash, dims = await asyncio.to_thread(
        _fetch_extension_thumbnail, video_id, thumb_url, title, artist
    )
    if len(_ext_thumb_cache) > 60:
        _ext_thumb_cache.clear()
    _ext_thumb_cache[cache_key] = (thumb, t_hash, dims)

    if thumb:
        cur = get_cached_media()
        if cur.get("source") == "extension" and cur.get("title") == title:
            cur["thumbnail"] = thumb
            cur["thumb_hash"] = t_hash
            _update_cache(cur, note=f"HD {dims[0]}x{dims[1]}" if dims[0] else "", force_broadcast=True)


def clear_extension():
    global _ext_active, _ext_playing
    with _lock:
        was_ext = _ext_active
        _ext_active = False
        _ext_playing = False
    if was_ext:
        trigger_refresh()


def optimistic_seek(target_seconds: float):
    cur = get_cached_media()
    dur = float(cur.get("duration", 0.0))
    clamped = max(0.0, float(target_seconds))
    if dur > 0:
        clamped = min(clamped, dur)
    cur["position"] = round(clamped, 2)
    cur["position_ts"] = time.time()
    _update_cache(cur, force_broadcast=True)


def _pick_session(manager):
    current = None
    try:
        current = manager.get_current_session()
    except Exception:
        pass

    sessions = []
    try:
        sessions = list(manager.get_sessions())
    except Exception:
        pass

    for s in sessions:
        try:
            pb = s.get_playback_info()
            if pb and pb.playback_status == PlaybackStatus.PLAYING:
                return s
        except Exception:
            continue

    if current is not None:
        return current
    return sessions[0] if sessions else None


async def _read_winrt_thumbnail(thumb_ref) -> tuple[str | None, str, tuple[int, int]]:
    if not thumb_ref:
        return None, "", (0, 0)
    stream = None
    try:
        stream = await asyncio.wait_for(thumb_ref.open_read_async(), timeout=1.5)
        content_type = getattr(stream, "content_type", "") or ""
        try:
            stream.seek(0)
        except Exception:
            pass

        chunks = bytearray()
        chunk_size = 65536
        while True:
            buf = Buffer(chunk_size)
            read_buf = await asyncio.wait_for(
                stream.read_async(buf, chunk_size, InputStreamOptions.READ_AHEAD),
                timeout=1.5,
            )
            length = int(getattr(read_buf, "length", 0) or 0)
            if length <= 0:
                break
            try:
                chunks.extend(memoryview(read_buf)[:length])
            except TypeError:
                reader = DataReader.from_buffer(read_buf)
                arr = bytearray(length)
                reader.read_bytes(arr)
                chunks.extend(arr)
            if len(chunks) > 5 * 1024 * 1024:
                break

        raw = bytes(chunks)
        if not raw:
            return None, "", (0, 0)

        dims = _get_image_dimensions(raw)
        data_url, t_hash = _to_data_url(raw, content_type)
        return data_url, t_hash, dims
    except Exception:
        return None, "", (0, 0)
    finally:
        if stream is not None:
            try:
                stream.close()
            except Exception:
                pass


async def _poll_loop():
    global _cached_manager, _wake_event
    _wake_event = asyncio.Event()

    if not WINRT_AVAILABLE:
        print("[Medya] WinRT yok, yalnizca tarayici eklentisi kullanilacak.", flush=True)
        return

    try:
        _cached_manager = await asyncio.wait_for(MediaManager.request_async(), timeout=4.0)
        print("[Medya] Windows medya servisi + tarayici eklenti koprusu hazir.", flush=True)
    except Exception as e:
        print(f"[Medya Uyari] Windows medya servisi baslatilamadi: {e}", flush=True)
        return

    while True:
        try:
            ext_on = is_extension_active()
            with _lock:
                ext_playing_now = _ext_playing

            session = _pick_session(_cached_manager)

            if ext_on:
                # Eklenti YouTube'u takip ederken sadece Spotify vb. harici bir uygulama aktif çalarsa WinRT devralır
                if ext_playing_now or not session:
                    session = None
                else:
                    src = (getattr(session, "source_app_user_model_id", "") or "").lower()
                    pb = session.get_playback_info()
                    is_browser = any(b in src for b in BROWSER_HINTS)
                    is_playing = pb is not None and pb.playback_status == PlaybackStatus.PLAYING
                    if is_browser or not is_playing:
                        session = None

            if not session:
                if not ext_on:
                    _update_cache(EMPTY_MEDIA)
            else:
                props = await asyncio.wait_for(session.try_get_media_properties_async(), timeout=1.5)
                playback = session.get_playback_info()
                source_app = getattr(session, "source_app_user_model_id", "") or ""

                title = (props.title or "").strip() if props else ""
                artist = (props.artist or "").strip() if props else ""
                playing = (
                    playback is not None
                    and playback.playback_status == PlaybackStatus.PLAYING
                )
                pos, dur, pos_ts = _get_session_timeline(session, playing)

                if not title and not artist:
                    if not ext_on:
                        _update_cache(EMPTY_MEDIA)
                else:
                    cache_key = (title, artist)
                    cached_hd = _hd_cache.get(cache_key)

                    if cached_hd is not None:
                        thumb, t_hash, dims = cached_hd
                        _update_cache({
                            "active": True,
                            "title": title or "Bilinmeyen Medya",
                            "artist": artist or "Medya",
                            "playing": playing,
                            "thumbnail": thumb,
                            "thumb_hash": t_hash,
                            "position": pos,
                            "duration": dur,
                            "position_ts": pos_ts,
                            "source": "winrt",
                        }, note=f"HD {dims[0]}x{dims[1]}" if dims[0] else "")
                    else:
                        win_thumb, win_hash, win_dims = await _read_winrt_thumbnail(
                            props.thumbnail if props else None
                        )

                        if win_thumb and win_dims[0] >= 480:
                            if len(_hd_cache) > 50:
                                _hd_cache.clear()
                            _hd_cache[cache_key] = (win_thumb, win_hash, win_dims)
                            _update_cache({
                                "active": True,
                                "title": title or "Bilinmeyen Medya",
                                "artist": artist or "Medya",
                                "playing": playing,
                                "thumbnail": win_thumb,
                                "thumb_hash": win_hash,
                                "position": pos,
                                "duration": dur,
                                "position_ts": pos_ts,
                                "source": "winrt",
                            }, note=f"WinRT {win_dims[0]}x{win_dims[1]}")
                        else:
                            if win_thumb:
                                _update_cache({
                                    "active": True,
                                    "title": title or "Bilinmeyen Medya",
                                    "artist": artist or "Medya",
                                    "playing": playing,
                                    "thumbnail": win_thumb,
                                    "thumb_hash": win_hash,
                                    "position": pos,
                                    "duration": dur,
                                    "position_ts": pos_ts,
                                    "source": "winrt",
                                })

                            hd_thumb, hd_hash, hd_dims = await asyncio.to_thread(
                                _fetch_hd_thumbnail, title, artist, source_app
                            )
                            final_thumb = hd_thumb or win_thumb
                            final_hash = hd_hash if hd_thumb else win_hash
                            final_dims = hd_dims if hd_thumb else win_dims

                            if len(_hd_cache) > 50:
                                _hd_cache.clear()
                            _hd_cache[cache_key] = (final_thumb, final_hash, final_dims)

                            pos, dur, pos_ts = _get_session_timeline(session, playing)
                            _update_cache({
                                "active": True,
                                "title": title or "Bilinmeyen Medya",
                                "artist": artist or "Medya",
                                "playing": playing,
                                "thumbnail": final_thumb,
                                "thumb_hash": final_hash,
                                "position": pos,
                                "duration": dur,
                                "position_ts": pos_ts,
                                "source": "winrt",
                            }, note=f"HD {final_dims[0]}x{final_dims[1]}" if final_dims[0] else "")
        except Exception as e:
            print(f"[Medya Uyari] Okuma hatasi: {e}", flush=True)

        try:
            await asyncio.wait_for(_wake_event.wait(), timeout=0.9)
            _wake_event.clear()
        except asyncio.TimeoutError:
            pass


def _thread_entry():
    global _worker_loop
    try:
        ctypes.windll.ole32.CoInitializeEx(None, 0)
    except Exception:
        pass

    _worker_loop = asyncio.new_event_loop()
    asyncio.set_event_loop(_worker_loop)
    try:
        _worker_loop.run_until_complete(_poll_loop())
    finally:
        _worker_loop.close()


def start_monitor():
    global _monitor_started
    if _monitor_started:
        return
    _monitor_started = True
    t = threading.Thread(target=_thread_entry, daemon=True, name="OpenDeckMedia")
    t.start()


def trigger_refresh():
    if _worker_loop and _wake_event:
        try:
            _worker_loop.call_soon_threadsafe(_wake_event.set)
        except Exception:
            pass


async def _winrt_control(action: str) -> bool:
    if not _cached_manager:
        return False
    session = _pick_session(_cached_manager)
    if not session:
        return False
    if action == "playpause":
        return bool(await asyncio.wait_for(session.try_toggle_play_pause_async(), timeout=1.0))
    if action == "nexttrack":
        return bool(await asyncio.wait_for(session.try_skip_next_async(), timeout=1.0))
    if action == "prevtrack":
        return bool(await asyncio.wait_for(session.try_skip_previous_async(), timeout=1.0))
    return False


async def _winrt_seek(target_seconds: float) -> bool:
    if not _cached_manager:
        return False
    session = _pick_session(_cached_manager)
    if not session:
        return False
    tl = session.get_timeline_properties()
    start_sec = _timespan_to_sec(tl.start_time) if tl else 0.0
    end_sec = _timespan_to_sec(tl.end_time) if tl else 0.0

    clamped = max(0.0, float(target_seconds))
    if end_sec > start_sec:
        clamped = min(clamped, end_sec - start_sec)

    ticks = int((start_sec + clamped) * 10_000_000)
    return bool(await asyncio.wait_for(session.try_change_playback_position_async(ticks), timeout=1.2))


def control_media_sync(action: str) -> bool:
    ok = False
    if WINRT_AVAILABLE and _worker_loop and _cached_manager:
        try:
            fut = asyncio.run_coroutine_threadsafe(_winrt_control(action), _worker_loop)
            ok = bool(fut.result(timeout=1.2))
        except Exception:
            ok = False

    if not ok and action in ("playpause", "nexttrack", "prevtrack"):
        pyautogui.press(action)
        ok = True

    print(f"[Medya Komut/Win] {action} -> {'OK' if ok else 'Basarisiz'}", flush=True)
    time.sleep(0.2)
    trigger_refresh()
    return ok


def seek_media_sync(target_seconds: float) -> bool:
    ok = False
    target = max(0.0, float(target_seconds))
    if WINRT_AVAILABLE and _worker_loop and _cached_manager:
        try:
            fut = asyncio.run_coroutine_threadsafe(_winrt_seek(target), _worker_loop)
            ok = bool(fut.result(timeout=1.5))
        except Exception:
            ok = False

    if ok:
        optimistic_seek(target)

    print(f"[Medya Sarma/Win] -> {int(target)}s ({'OK' if ok else 'Basarisiz'})", flush=True)
    time.sleep(0.15)
    trigger_refresh()
    return ok


def seek_relative_sync(delta_seconds: float) -> bool:
    cur = get_cached_media()
    target = max(0.0, float(cur.get("position", 0.0)) + float(delta_seconds))
    dur = float(cur.get("duration", 0.0))
    if dur > 0:
        target = min(target, dur)
    return seek_media_sync(target)