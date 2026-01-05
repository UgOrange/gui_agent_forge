from __future__ import annotations

from typing import Any

from copilot_agent_client.mcp_agent_loop import gui_agent_loop
from copilot_agent_server.local_server import LocalServer

from gui_agent_forge.adapters.base import BaseAdapter, AdapterError


class GelabAdapter(BaseAdapter):
    def __init__(self, config: dict):
        if "agent_loop_config" not in config:
            raise AdapterError("GelabAdapter requires agent_loop_config")
        if "server_config" not in config:
            raise AdapterError("GelabAdapter requires server_config")
        self.agent_loop_config = config["agent_loop_config"]
        self.server_config = config["server_config"]
        self.reply_mode = config.get("reply_mode", "pass_to_client")

        self.enable_intermediate_logs = config.get("enable_intermediate_logs", False)
        self.enable_intermediate_image_caption = config.get("enable_intermediate_image_caption", False)
        self.enable_intermediate_screenshots = config.get("enable_intermediate_screenshots", False)
        self.enable_final_screenshot = config.get("enable_final_screenshot", False)
        self.enable_final_image_caption = config.get("enable_final_image_caption", False)

        self.server = LocalServer(self.server_config)

    def _run_loop(
        self,
        device_id: str,
        task: str | None,
        session_id: str | None,
        reply_from_client: str | None,
        max_steps: int,
        extra_info: dict | None,
        reset_environment: bool,
    ) -> dict[str, Any]:
        return gui_agent_loop(
            agent_server=self.server,
            agent_loop_config=self.agent_loop_config,
            device_id=device_id,
            max_steps=max_steps,
            enable_intermediate_logs=self.enable_intermediate_logs,
            enable_intermediate_image_caption=self.enable_intermediate_image_caption,
            enable_intermediate_screenshots=self.enable_intermediate_screenshots,
            enable_final_screenshot=self.enable_final_screenshot,
            enable_final_image_caption=self.enable_final_image_caption,
            reply_mode=self.reply_mode,
            task=task,
            session_id=session_id,
            reply_from_client=reply_from_client,
            reset_environment=reset_environment,
            reflush_app=reset_environment,
            extra_info=extra_info or {},
        )

    def start_task(self, device_id: str, task: str, max_steps: int, extra_info: dict | None = None) -> dict[str, Any]:
        return self._run_loop(
            device_id=device_id,
            task=task,
            session_id=None,
            reply_from_client=None,
            max_steps=max_steps,
            extra_info=extra_info,
            reset_environment=True,
        )

    def continue_task(
        self,
        device_id: str,
        session_id: str,
        reply: str | None,
        task: str | None,
        max_steps: int,
    ) -> dict[str, Any]:
        _ = task
        return self._run_loop(
            device_id=device_id,
            task=None,
            session_id=session_id,
            reply_from_client=reply,
            max_steps=max_steps,
            extra_info=None,
            reset_environment=False,
        )
