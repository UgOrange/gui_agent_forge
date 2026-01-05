from __future__ import annotations

from typing import Any


class AdapterError(RuntimeError):
    pass


class BaseAdapter:
    def start_task(self, device_id: str, task: str, max_steps: int, extra_info: dict | None = None) -> dict[str, Any]:
        raise NotImplementedError

    def continue_task(
        self,
        device_id: str,
        session_id: str,
        reply: str | None,
        task: str | None,
        max_steps: int,
    ) -> dict[str, Any]:
        raise NotImplementedError
