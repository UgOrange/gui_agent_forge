from __future__ import annotations

import base64
import hashlib
import re
import subprocess
from dataclasses import dataclass
from typing import Any


@dataclass
class AdbKeyboardConfig:
    ime_id: str = "com.android.adbkeyboard/.AdbIME"


@dataclass
class AdbConfig:
    adb_path: str = "adb"
    timeout_sec: int = 30
    adb_keyboard: AdbKeyboardConfig = AdbKeyboardConfig()


class AdbClient:
    def __init__(self, config: AdbConfig):
        self.config = config

    def run(
        self,
        args: list[str],
        device_id: str | None = None,
        capture_output: bool = True,
        text: bool = True,
        check: bool = True,
    ) -> subprocess.CompletedProcess:
        cmd = [self.config.adb_path]
        if device_id:
            cmd += ["-s", device_id]
        cmd += args
        return subprocess.run(
            cmd,
            capture_output=capture_output,
            text=text,
            check=check,
            timeout=self.config.timeout_sec,
        )

    def list_devices(self) -> list[str]:
        result = self.run(["devices"], device_id=None)
        devices = []
        for line in result.stdout.splitlines():
            if not line.strip() or line.startswith("List of devices"):
                continue
            parts = line.split()
            if len(parts) >= 2 and parts[1] == "device":
                devices.append(parts[0])
        return devices

    def get_screenshot_b64(self, device_id: str) -> dict[str, Any]:
        result = self.run(["exec-out", "screencap", "-p"], device_id=device_id, text=False)
        image_bytes = result.stdout
        image_b64 = base64.b64encode(image_bytes).decode("utf-8")
        image_hash = hashlib.sha1(image_bytes).hexdigest()
        return {
            "b64": image_b64,
            "sha1": image_hash,
            "content_type": "image/png",
        }

    def get_current_app(self, device_id: str) -> str | None:
        result = self.run(["shell", "dumpsys", "window", "windows"], device_id=device_id)
        for line in result.stdout.splitlines():
            if "mCurrentFocus" in line or "mFocusedApp" in line:
                match = re.search(r"\{.*?\s([\w\.]+)/([\w\./]+)\}", line)
                if match:
                    return f"{match.group(1)}/{match.group(2)}"
        return None

    def get_notifications(self, device_id: str) -> dict[str, Any]:
        result = self.run(["shell", "dumpsys", "notification", "--noredact"], device_id=device_id)
        raw = result.stdout
        notifications = []
        current = {}
        for line in raw.splitlines():
            line = line.strip()
            if line.startswith("NotificationRecord"):
                if current:
                    notifications.append(current)
                current = {"raw": line}
                continue
            if "android.title=" in line:
                current["title"] = line.split("android.title=", 1)[1]
            if "android.text=" in line:
                current["text"] = line.split("android.text=", 1)[1]
            if "tickerText=" in line:
                current["ticker"] = line.split("tickerText=", 1)[1]
        if current:
            notifications.append(current)
        return {
            "parsed": notifications,
            "raw": raw,
        }

    def get_ui_xml(self, device_id: str) -> str | None:
        try:
            self.run(["shell", "uiautomator", "dump", "/sdcard/uidump.xml"], device_id=device_id)
            result = self.run(["exec-out", "cat", "/sdcard/uidump.xml"], device_id=device_id)
            return result.stdout
        except subprocess.CalledProcessError:
            return None

    def input_text_adb_keyboard(self, device_id: str, text: str) -> dict[str, Any]:
        ime_id = self.config.adb_keyboard.ime_id
        try:
            self.run(["shell", "ime", "enable", ime_id], device_id=device_id)
            self.run(["shell", "ime", "set", ime_id], device_id=device_id)
            self.run(
                ["shell", "am", "broadcast", "-a", "ADB_INPUT_TEXT", "--es", "msg", text],
                device_id=device_id,
            )
            return {"ok": True}
        except subprocess.CalledProcessError as exc:
            return {"ok": False, "error": str(exc)}

    def keyevent(self, device_id: str, keycode: int) -> dict[str, Any]:
        try:
            self.run(["shell", "input", "keyevent", str(keycode)], device_id=device_id)
            return {"ok": True}
        except subprocess.CalledProcessError as exc:
            return {"ok": False, "error": str(exc)}
