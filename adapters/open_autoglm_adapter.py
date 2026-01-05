from __future__ import annotations

from typing import Any
import uuid

from gui_agent_forge.adapters.base import BaseAdapter, AdapterError
from gui_agent_forge.adapters.http_adapter import HttpAdapter


class OpenAutoGLMAdapter(BaseAdapter):
    def __init__(self, config: dict):
        self.mode = config.get("mode", "python")
        self.model_config = config.get("model_config", {})
        self.agent_config = config.get("agent_config", {})
        self.sessions: dict[str, dict[str, Any]] = {}

        if self.mode == "http":
            http_config = config.get("http", {})
            self.http_adapter = HttpAdapter(http_config)
            return

        self.http_adapter = None
        try:
            from phone_agent import PhoneAgent, ModelConfig
        except ImportError:
            try:
                from phone_agent import PhoneAgent  # type: ignore
                from phone_agent.model import ModelConfig  # type: ignore
            except ImportError as exc:
                raise AdapterError(
                    "Open-AutoGLM python mode requires phone_agent package. "
                    "Install Open-AutoGLM and its dependencies."
                ) from exc
        try:
            from phone_agent.agent import AgentConfig
        except ImportError:
            try:
                from phone_agent.config import AgentConfig  # type: ignore
            except ImportError as exc:
                raise AdapterError(
                    "Open-AutoGLM python mode requires AgentConfig. "
                    "Please verify the Open-AutoGLM installation."
                ) from exc
        try:
            PhoneAgent
            ModelConfig
            AgentConfig
        except NameError as exc:
            raise AdapterError(
                "Open-AutoGLM python mode requires phone_agent package. "
                "Install Open-AutoGLM and its dependencies."
            ) from exc

        self.PhoneAgent = PhoneAgent
        self.ModelConfig = ModelConfig
        self.AgentConfig = AgentConfig

    def _build_agent(self, device_id: str, max_steps: int):
        agent_kwargs = dict(self.agent_config)
        agent_kwargs.setdefault("device_id", device_id)
        agent_kwargs.setdefault("max_steps", max_steps)
        agent_config = self.AgentConfig(**agent_kwargs)
        model_config = self.ModelConfig(**self.model_config)
        return self.PhoneAgent(model_config=model_config, agent_config=agent_config)

    def start_task(self, device_id: str, task: str, max_steps: int, extra_info: dict | None = None) -> dict[str, Any]:
        if self.mode == "http" and self.http_adapter:
            return self.http_adapter.start_task(device_id, task, max_steps, extra_info)

        agent = self._build_agent(device_id, max_steps)
        result = agent.run(task)
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {
            "agent": agent,
            "device_id": device_id,
            "last_task": task,
        }
        return {
            "session_id": session_id,
            "result": result,
        }

    def continue_task(
        self,
        device_id: str,
        session_id: str,
        reply: str | None,
        task: str | None,
        max_steps: int,
    ) -> dict[str, Any]:
        if self.mode == "http" and self.http_adapter:
            return self.http_adapter.continue_task(device_id, session_id, reply, task, max_steps)

        session = self.sessions.get(session_id)
        if not session:
            raise AdapterError(f"Unknown session_id: {session_id}")
        if session.get("device_id") != device_id:
            raise AdapterError("device_id does not match session device_id")

        agent = session["agent"]
        last_task = session.get("last_task")
        if task:
            next_task = task
        elif reply:
            next_task = f"Continue the previous task: {last_task}. User reply: {reply}"
        else:
            next_task = f"Continue the previous task: {last_task}."

        result = agent.run(next_task)
        session["last_task"] = next_task
        return {
            "session_id": session_id,
            "result": result,
        }
