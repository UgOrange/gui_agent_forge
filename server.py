from __future__ import annotations

import argparse
from typing import Any

from fastmcp import FastMCP

from gui_agent_forge.adapters import AdapterRegistry, AdapterError
from gui_agent_forge.state.collector import StateCollector
from gui_agent_forge.utils.config import load_config


def build_server(config: dict) -> FastMCP:
    mcp = FastMCP(
        name="Universal-GUI-Gateway",
        instructions="Tools for device state and GUI task execution across multiple adapters.",
    )

    registry = AdapterRegistry(config)
    collector = StateCollector(config.get("device"), config.get("state"))

    @mcp.tool
    def list_devices() -> list[str]:
        return collector.list_devices()

    @mcp.tool
    def get_state(device_id: str, detail_level: str | None = None) -> dict[str, Any]:
        return collector.get_state(device_id, detail_level)

    @mcp.tool
    def execute_task(
        device_id: str,
        task: str,
        adapter: str | None = None,
        max_steps: int = 20,
        extra_info: dict | None = None,
    ) -> dict[str, Any]:
        adapter_impl = registry.get(adapter)
        return adapter_impl.start_task(device_id, task, max_steps, extra_info)

    @mcp.tool
    def continue_task(
        device_id: str,
        session_id: str,
        adapter: str | None = None,
        reply: str | None = None,
        task: str | None = None,
        max_steps: int = 20,
    ) -> dict[str, Any]:
        adapter_impl = registry.get(adapter)
        return adapter_impl.continue_task(device_id, session_id, reply, task, max_steps)

    @mcp.tool
    def reset_device(device_id: str) -> dict[str, Any]:
        return collector.reset_device(device_id)

    @mcp.tool
    def send_text(device_id: str, text: str, method: str = "adb_keyboard") -> dict[str, Any]:
        return collector.input_text(device_id, text, method=method)

    @mcp.tool
    def keyevent(device_id: str, keycode: int) -> dict[str, Any]:
        return collector.keyevent(device_id, keycode)

    return mcp


def main() -> None:
    parser = argparse.ArgumentParser(description="Universal GUI Gateway MCP server")
    parser.add_argument("--config", default=None, help="Path to gateway config yaml")
    args = parser.parse_args()

    config = load_config(args.config)
    mcp = build_server(config)
    port = config.get("mcp", {}).get("port", 9010)
    mcp.run(transport="http", port=port)


if __name__ == "__main__":
    try:
        main()
    except AdapterError as exc:
        raise SystemExit(str(exc))
