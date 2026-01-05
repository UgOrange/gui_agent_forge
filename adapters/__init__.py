from __future__ import annotations

from typing import Any

from gui_agent_forge.adapters.base import BaseAdapter, AdapterError
from gui_agent_forge.adapters.gelab_adapter import GelabAdapter
from gui_agent_forge.adapters.http_adapter import HttpAdapter
from gui_agent_forge.adapters.open_autoglm_adapter import OpenAutoGLMAdapter


class AdapterRegistry:
    def __init__(self, config: dict):
        self.adapters: dict[str, BaseAdapter] = {}
        self.adapter_configs: dict[str, dict] = {}
        for adapter_cfg in config.get("adapters", []):
            name = adapter_cfg.get("name")
            adapter_type = adapter_cfg.get("type")
            if not name or not adapter_type:
                raise AdapterError("Each adapter must have name and type")
            if adapter_cfg.get("enabled", True) is False:
                continue
            self.adapter_configs[name] = adapter_cfg

        self.default_adapter = config.get("default_adapter")
        if self.default_adapter and self.default_adapter not in self.adapter_configs:
            raise AdapterError("default_adapter must exist in adapters list")

    def _build_adapter(self, adapter_type: str, config: dict) -> BaseAdapter:
        if adapter_type == "gelab_local":
            return GelabAdapter(config)
        if adapter_type == "open_autoglm":
            return OpenAutoGLMAdapter(config)
        if adapter_type == "http":
            return HttpAdapter(config)
        raise AdapterError(f"Unknown adapter type: {adapter_type}")

    def get(self, name: str | None) -> BaseAdapter:
        if name:
            if name not in self.adapter_configs:
                raise AdapterError(f"Unknown adapter name: {name}")
            return self._get_or_create(name)
        if self.default_adapter:
            return self._get_or_create(self.default_adapter)
        raise AdapterError("No adapter specified and no default_adapter configured")

    def _get_or_create(self, name: str) -> BaseAdapter:
        if name in self.adapters:
            return self.adapters[name]
        adapter_cfg = self.adapter_configs[name]
        adapter_type = adapter_cfg.get("type")
        adapter = self._build_adapter(adapter_type, adapter_cfg)
        self.adapters[name] = adapter
        return adapter

__all__ = ["AdapterRegistry", "AdapterError"]
