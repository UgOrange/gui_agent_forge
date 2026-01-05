from __future__ import annotations

from typing import Any
import requests

from gui_agent_forge.adapters.base import BaseAdapter, AdapterError


class HttpAdapter(BaseAdapter):
    def __init__(self, config: dict):
        self.base_url = config.get("base_url", "").rstrip("/")
        self.timeout = config.get("timeout_sec", 120)
        self.start_endpoint = config.get("start_endpoint", "/start_task")
        self.continue_endpoint = config.get("continue_endpoint", "/continue_task")
        if not self.base_url:
            raise AdapterError("HttpAdapter requires base_url")

    def _post(self, endpoint: str, payload: dict) -> dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        try:
            response = requests.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except Exception as exc:
            raise AdapterError(f"HttpAdapter request failed: {exc}") from exc

    def start_task(self, device_id: str, task: str, max_steps: int, extra_info: dict | None = None) -> dict[str, Any]:
        payload = {
            "device_id": device_id,
            "task": task,
            "max_steps": max_steps,
            "extra_info": extra_info or {},
        }
        return self._post(self.start_endpoint, payload)

    def continue_task(
        self,
        device_id: str,
        session_id: str,
        reply: str | None,
        task: str | None,
        max_steps: int,
    ) -> dict[str, Any]:
        payload = {
            "device_id": device_id,
            "session_id": session_id,
            "reply": reply,
            "task": task,
            "max_steps": max_steps,
        }
        return self._post(self.continue_endpoint, payload)
