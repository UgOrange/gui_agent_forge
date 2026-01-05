from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

from gui_agent_forge.device import AdbClient, AdbConfig, AdbKeyboardConfig


@dataclass
class StateConfig:
    include_screenshot: bool = True
    include_notifications: bool = True
    include_ui_xml: bool = False


class StateCollector:
    def __init__(self, device_config: dict | None = None, state_config: dict | None = None):
        device_config = device_config or {}
        keyboard_config = device_config.get("adb_keyboard", {})
        adb_config = AdbConfig(
            adb_path=device_config.get("adb_path", "adb"),
            timeout_sec=device_config.get("timeout_sec", 30),
            adb_keyboard=AdbKeyboardConfig(
                ime_id=keyboard_config.get("ime_id", "com.android.adbkeyboard/.AdbIME")
            ),
        )
        self.adb = AdbClient(adb_config)

        state_cfg = state_config or {}
        self.state_config = StateConfig(
            include_screenshot=state_cfg.get("include_screenshot", True),
            include_notifications=state_cfg.get("include_notifications", True),
            include_ui_xml=state_cfg.get("include_ui_xml", False),
        )

    def list_devices(self) -> list[str]:
        return self.adb.list_devices()

    def get_state(self, device_id: str, detail_level: str | None = None) -> dict[str, Any]:
        detail_level = detail_level or "default"
        include_screenshot = self.state_config.include_screenshot or detail_level == "full"
        include_notifications = self.state_config.include_notifications
        include_ui_xml = self.state_config.include_ui_xml or detail_level == "full"

        if detail_level == "lite":
            include_screenshot = False
            include_ui_xml = False

        state: dict[str, Any] = {
            "device_id": device_id,
            "timestamp": time.time(),
            "current_app": self.adb.get_current_app(device_id),
        }

        if include_notifications:
            state["notifications"] = self.adb.get_notifications(device_id)

        if include_screenshot:
            state["screenshot"] = self.adb.get_screenshot_b64(device_id)

        if include_ui_xml:
            state["ui_xml"] = self.adb.get_ui_xml(device_id)

        return state

    def reset_device(self, device_id: str) -> dict[str, Any]:
        return self.adb.keyevent(device_id, 3)

    def input_text(self, device_id: str, text: str, method: str = "adb_keyboard") -> dict[str, Any]:
        if method == "adb_keyboard":
            return self.adb.input_text_adb_keyboard(device_id, text)
        return {"ok": False, "error": f"Unsupported input method: {method}"}

    def keyevent(self, device_id: str, keycode: int) -> dict[str, Any]:
        return self.adb.keyevent(device_id, keycode)
