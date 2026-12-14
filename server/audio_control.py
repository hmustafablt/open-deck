import queue
import threading
from concurrent.futures import Future
from ctypes import HRESULT, POINTER, byref, c_int, c_void_p, cast
from ctypes.wintypes import LPCWSTR
from typing import Any, Callable, Dict, List, Optional, Tuple

DEVICE_STATE_ACTIVE = 0x00000001
STGM_READ = 0

try:
    import comtypes
    from comtypes import CLSCTX_ALL, COMMETHOD, GUID, IUnknown
    from pycaw.pycaw import (
        EDataFlow,
        ERole,
        IAudioEndpointVolume,
        IMMDeviceEnumerator,
    )

    try:
        from pycaw.api.mmdeviceapi.depend.structures import PROPERTYKEY
    except Exception:
        PROPERTYKEY = None

    CLSID_MMDeviceEnumerator = GUID("{BCDE0395-E52F-467C-8E3D-C4579291692E}")
    PKEY_FRIENDLY_NAME_GUID = GUID("{A45C254E-DF1C-4EFD-8020-67D146A850E0}")
    PKEY_FRIENDLY_NAME_PID = 14

    CLSID_PolicyConfigClient = GUID("{870AF99C-171D-4F9E-AF0D-E63DF40C2BC9}")
    CLSID_PolicyConfigVistaClient = GUID("{294935CE-F637-4E7C-A41B-AB255460B862}")

    class IPolicyConfig(IUnknown):
        _iid_ = GUID("{F8679F50-850A-41CF-9C72-430F290290C8}")
        _methods_ = [
            COMMETHOD([], HRESULT, "GetMixFormat", (["in"], LPCWSTR, "a"), (["in"], c_void_p, "b")),
            COMMETHOD([], HRESULT, "GetDeviceFormat", (["in"], LPCWSTR, "a"), (["in"], c_int, "b"), (["in"], c_void_p, "c")),
            COMMETHOD([], HRESULT, "ResetDeviceFormat", (["in"], LPCWSTR, "a")),
            COMMETHOD([], HRESULT, "SetDeviceFormat", (["in"], LPCWSTR, "a"), (["in"], c_void_p, "b"), (["in"], c_void_p, "c")),
            COMMETHOD([], HRESULT, "GetProcessingPeriod", (["in"], LPCWSTR, "a"), (["in"], c_int, "b"), (["in"], c_void_p, "c"), (["in"], c_void_p, "d")),
            COMMETHOD([], HRESULT, "SetProcessingPeriod", (["in"], LPCWSTR, "a"), (["in"], c_void_p, "b")),
            COMMETHOD([], HRESULT, "GetShareMode", (["in"], LPCWSTR, "a"), (["in"], c_void_p, "b")),
            COMMETHOD([], HRESULT, "SetShareMode", (["in"], LPCWSTR, "a"), (["in"], c_void_p, "b")),
            COMMETHOD([], HRESULT, "GetPropertyValue", (["in"], LPCWSTR, "a"), (["in"], c_void_p, "b"), (["in"], c_void_p, "c")),
            COMMETHOD([], HRESULT, "SetPropertyValue", (["in"], LPCWSTR, "a"), (["in"], c_void_p, "b"), (["in"], c_void_p, "c")),
            COMMETHOD([], HRESULT, "SetDefaultEndpoint", (["in"], LPCWSTR, "wszDeviceId"), (["in"], c_int, "eRole")),
            COMMETHOD([], HRESULT, "SetEndpointVisibility", (["in"], LPCWSTR, "wszDeviceId"), (["in"], c_int, "bVisible")),
        ]

    class IPolicyConfigVista(IUnknown):
        _iid_ = GUID("{568B9108-44BF-40B4-9006-86AFE5B5A620}")
        _methods_ = [
            COMMETHOD([], HRESULT, "GetMixFormat", (["in"], LPCWSTR, "a"), (["in"], c_void_p, "b")),
            COMMETHOD([], HRESULT, "GetDeviceFormat", (["in"], LPCWSTR, "a"), (["in"], c_int, "b"), (["in"], c_void_p, "c")),
            COMMETHOD([], HRESULT, "SetDeviceFormat", (["in"], LPCWSTR, "a"), (["in"], c_void_p, "b"), (["in"], c_void_p, "c")),
            COMMETHOD([], HRESULT, "GetProcessingPeriod", (["in"], LPCWSTR, "a"), (["in"], c_int, "b"), (["in"], c_void_p, "c"), (["in"], c_void_p, "d")),
            COMMETHOD([], HRESULT, "SetProcessingPeriod", (["in"], LPCWSTR, "a"), (["in"], c_void_p, "b")),
            COMMETHOD([], HRESULT, "GetShareMode", (["in"], LPCWSTR, "a"), (["in"], c_void_p, "b")),
            COMMETHOD([], HRESULT, "SetShareMode", (["in"], LPCWSTR, "a"), (["in"], c_void_p, "b")),
            COMMETHOD([], HRESULT, "GetPropertyValue", (["in"], LPCWSTR, "a"), (["in"], c_void_p, "b"), (["in"], c_void_p, "c")),
            COMMETHOD([], HRESULT, "SetPropertyValue", (["in"], LPCWSTR, "a"), (["in"], c_void_p, "b"), (["in"], c_void_p, "c")),
            COMMETHOD([], HRESULT, "SetDefaultEndpoint", (["in"], LPCWSTR, "wszDeviceId"), (["in"], c_int, "eRole")),
            COMMETHOD([], HRESULT, "SetEndpointVisibility", (["in"], LPCWSTR, "wszDeviceId"), (["in"], c_int, "bVisible")),
        ]

    PYCAW_AVAILABLE = True
except Exception:
    PYCAW_AVAILABLE = False
    PROPERTYKEY = None


class AudioController:
    def __init__(self):
        self._start_lock = threading.Lock()
        self._queue: "queue.Queue[Optional[Tuple[Callable[[Any], Any], Future]]]" = queue.Queue()
        self._thread: Optional[threading.Thread] = None
        self._device_name_cache: Dict[str, str] = {}

    @property
    def available(self) -> bool:
        return PYCAW_AVAILABLE

    def _ensure_worker(self):
        if self._thread is not None and self._thread.is_alive():
            return
        with self._start_lock:
            if self._thread is None or not self._thread.is_alive():
                self._thread = threading.Thread(
                    target=self._worker_loop,
                    name="AudioCOMWorker",
                    daemon=True,
                )
                self._thread.start()

    def _create_enumerator(self):
        return comtypes.CoCreateInstance(
            CLSID_MMDeviceEnumerator,
            IMMDeviceEnumerator,
            comtypes.CLSCTX_INPROC_SERVER,
        )

    def _worker_loop(self):
        comtypes.CoInitialize()
        enumerator = None
        try:
            enumerator = self._create_enumerator()
            while True:
                item = self._queue.get()
                if item is None:
                    break
                fn, fut = item
                try:
                    if enumerator is None:
                        enumerator = self._create_enumerator()
                    result = fn(enumerator)
                    if not fut.done():
                        fut.set_result(result)
                except Exception as exc:
                    if not fut.done():
                        fut.set_exception(exc)
        finally:
            enumerator = None
            try:
                comtypes.CoUninitialize()
            except Exception:
                pass

    def _run_com(self, fn: Callable[[Any], Any], default: Any, timeout: float = 2.5) -> Any:
        if not PYCAW_AVAILABLE:
            return default
        self._ensure_worker()
        fut: Future = Future()
        self._queue.put((fn, fut))
        try:
            return fut.result(timeout=timeout)
        except Exception:
            return default

    def _get_capture_endpoint(self, enumerator, role_value: int):
        try:
            device = enumerator.GetDefaultAudioEndpoint(
                EDataFlow.eCapture.value, role_value
            )
            if device is None:
                return None
            interface = device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            return cast(interface, POINTER(IAudioEndpointVolume))
        except Exception:
            return None

    def _read_device_name_com(self, raw_dev, device_id: str) -> str:
        cached = self._device_name_cache.get(device_id)
        if cached:
            return cached

        name = ""
        if PROPERTYKEY is not None:
            try:
                store = raw_dev.OpenPropertyStore(STGM_READ)
                if store is not None:
                    pkey = PROPERTYKEY()
                    pkey.fmtid = PKEY_FRIENDLY_NAME_GUID
                    pkey.pid = PKEY_FRIENDLY_NAME_PID
                    pv = store.GetValue(byref(pkey))
                    val = pv.GetValue()
                    if val:
                        name = str(val).strip()
            except Exception:
                name = ""

        if not name:
            name = device_id

        self._device_name_cache[device_id] = name
        return name

    def _read_mic_muted_com(self, enumerator) -> Optional[bool]:
        for role in (ERole.eConsole.value, ERole.eCommunications.value):
            ep = self._get_capture_endpoint(enumerator, role)
            if ep is not None:
                return bool(ep.GetMute())
        return None

    def _toggle_mic_mute_com(self, enumerator) -> Optional[bool]:
        endpoints = []
        for role in (ERole.eConsole.value, ERole.eCommunications.value):
            ep = self._get_capture_endpoint(enumerator, role)
            if ep is not None:
                endpoints.append(ep)
        if not endpoints:
            return None

        current_muted = bool(endpoints[0].GetMute())
        new_muted = not current_muted
        mute_val = 1 if new_muted else 0

        for ep in endpoints:
            try:
                ep.SetMute(mute_val, None)
            except Exception:
                pass

        return new_muted

    def _get_default_playback_com(self, enumerator) -> Optional[Dict[str, str]]:
        try:
            raw_dev = enumerator.GetDefaultAudioEndpoint(
                EDataFlow.eRender.value, ERole.eConsole.value
            )
            if raw_dev is None:
                return None
            dev_id = raw_dev.GetId()
            if not dev_id:
                return None
            dev_id_str = str(dev_id)
            name = self._read_device_name_com(raw_dev, dev_id_str)
            return {"id": dev_id_str, "name": name}
        except Exception:
            return None

    def _get_playback_devices_com(self, enumerator) -> List[Dict[str, object]]:
        default_info = self._get_default_playback_com(enumerator)
        default_id = default_info["id"] if default_info else None

        collection = enumerator.EnumAudioEndpoints(
            EDataFlow.eRender.value, DEVICE_STATE_ACTIVE
        )
        count = collection.GetCount()
        devices: List[Dict[str, object]] = []
        for i in range(count):
            try:
                raw_dev = collection.Item(i)
                if raw_dev is None:
                    continue
                dev_id = raw_dev.GetId()
                if not dev_id:
                    continue
                dev_id_str = str(dev_id)
                name = self._read_device_name_com(raw_dev, dev_id_str)
                devices.append({
                    "id": dev_id_str,
                    "name": name,
                    "is_default": dev_id_str == default_id,
                })
            except Exception:
                continue

        devices.sort(key=lambda d: (str(d["name"]).lower(), str(d["id"])))
        return devices

    def _set_default_endpoint_com(self, device_id: str) -> bool:
        for clsid, iface in (
            (CLSID_PolicyConfigClient, IPolicyConfig),
            (CLSID_PolicyConfigVistaClient, IPolicyConfigVista),
        ):
            try:
                policy = comtypes.CoCreateInstance(
                    clsid, iface, comtypes.CLSCTX_INPROC_SERVER
                )
                for role in (
                    ERole.eConsole.value,
                    ERole.eMultimedia.value,
                    ERole.eCommunications.value,
                ):
                    policy.SetDefaultEndpoint(device_id, role)
                return True
            except Exception:
                continue
        return False

    def get_live_status(self) -> Tuple[Optional[bool], Optional[Dict[str, str]]]:
        def _task(enumerator):
            mic_muted = self._read_mic_muted_com(enumerator)
            out_dev = self._get_default_playback_com(enumerator)
            return mic_muted, out_dev

        return self._run_com(_task, (None, None))

    def get_mic_muted(self) -> Optional[bool]:
        mic_muted, _ = self.get_live_status()
        return mic_muted

    def toggle_mic_mute(self) -> Optional[bool]:
        return self._run_com(self._toggle_mic_mute_com, None)

    def get_playback_devices(self) -> List[Dict[str, object]]:
        return self._run_com(self._get_playback_devices_com, [])

    def cycle_playback_device(
        self, preferred_keywords: Optional[List[str]] = None
    ) -> Optional[Dict[str, object]]:
        def _task(enumerator):
            devices = self._get_playback_devices_com(enumerator)
            if not devices:
                return None

            candidates = devices
            if preferred_keywords:
                matched: List[Dict[str, object]] = []
                seen_ids = set()
                for kw in preferred_keywords:
                    kw_low = str(kw).strip().lower()
                    if not kw_low:
                        continue
                    for d in devices:
                        dev_id = str(d["id"])
                        if dev_id not in seen_ids and kw_low in str(d["name"]).lower():
                            matched.append(d)
                            seen_ids.add(dev_id)
                if len(matched) >= 2:
                    candidates = matched

            current_idx = next(
                (idx for idx, d in enumerate(candidates) if d.get("is_default")),
                -1,
            )
            next_idx = (current_idx + 1) % len(candidates)
            target = candidates[next_idx]

            if len(candidates) == 1 and target.get("is_default"):
                return {
                    "id": str(target["id"]),
                    "name": str(target["name"]),
                    "changed": False,
                }

            if self._set_default_endpoint_com(str(target["id"])):
                return {
                    "id": str(target["id"]),
                    "name": str(target["name"]),
                    "changed": True,
                }
            return None

        return self._run_com(_task, None)

    def close(self):
        if self._thread is not None and self._thread.is_alive():
            self._queue.put(None)
            self._thread.join(timeout=1.0)