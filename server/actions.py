import ctypes
import os
import subprocess
import webbrowser

VK_MAP = {
    "win": 0x5B,
    "ctrl": 0x11,
    "alt": 0x12,
    "shift": 0x10,
    "r": 0x52,
    "s": 0x53,
    "media_play_pause": 0xB3,
    "media_next": 0xB0,
    "media_prev": 0xB1,
    "volume_mute": 0xAD,
}

KEYEVENTF_KEYUP = 0x0002


def press_key(vk: int):
    ctypes.windll.user32.keybd_event(vk, 0, 0, 0)


def release_key(vk: int):
    ctypes.windll.user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)


def tap_key(vk: int):
    press_key(vk)
    release_key(vk)


def send_hotkey(keys: list[str]):
    vks = [VK_MAP[k.lower()] for k in keys if k.lower() in VK_MAP]
    if not vks:
        return
    for vk in vks:
        press_key(vk)
    for vk in reversed(vks):
        release_key(vk)


def send_media_key(action: str):
    mapping = {
        "playpause": "media_play_pause",
        "nexttrack": "media_next",
        "prevtrack": "media_prev",
    }
    key_name = mapping.get(str(action).lower())
    if key_name and key_name in VK_MAP:
        tap_key(VK_MAP[key_name])


def toggle_mute():
    tap_key(VK_MAP["volume_mute"])


def execute_button(btn: dict) -> str:
    btn_type = btn.get("type", "")
    value = btn.get("value", "")
    label = btn.get("label", btn.get("id", "Komut"))

    if btn_type == "url":
        if value:
            webbrowser.open(value)
        return f"{label} açıldı"

    if btn_type == "cmd":
        if value:
            subprocess.Popen(value, shell=True)
        return f"{label} çalıştırıldı"

    if btn_type == "app":
        if not value:
            return f"{label}: hedef boş"
        args = btn.get("args", [])
        if "://" in value and not os.path.exists(value):
            subprocess.Popen(["cmd", "/c", "start", "", value], shell=False)
        else:
            cmd_list = [value] + (args if isinstance(args, list) else [])
            subprocess.Popen(cmd_list, shell=False)
        return f"{label} başlatılıyor"

    if btn_type == "hotkey":
        if isinstance(value, list):
            send_hotkey(value)
        return f"{label} tetiklendi"

    if btn_type == "mute_toggle":
        toggle_mute()
        return "Ses durumu değiştirildi"

    if btn_type == "media":
        send_media_key(str(value))
        return label

    return f"{label} işlendi"