# Universal GUI Gateway (MCP)

A lightweight, model-agnostic MCP gateway for mobile GUI automation. It exposes a stable tool surface for planners (Claude/Codex/etc.), while adapters plug in different GUI models (GELab-Zero, Open-AutoGLM, or HTTP services).

This project is designed for **soft-flow** execution: the planner decides how to loop, branch, recover, and stop. The gateway only provides state + action primitives.

## Features
- **Model-agnostic adapters**: swap GUI models without changing planner logic.
- **MCP-first**: simple tool surface for advanced agents.
- **Android support**: ADB-based device control and state collection.
- **ADB Keyboard**: reliable text input via `com.android.adbkeyboard/.AdbIME`.
- **State collection**: screenshot + notifications + current app (+ optional UI XML).

## Repository Layout
```
gui_agent_forge/
  adapters/                # GUI model adapters
  config/                  # Gateway config files
  device/                  # ADB device helpers
  state/                   # State collection
  utils/                   # Config utilities
  server.py                # MCP server entry
  README.md
  AGENT.md
```

## Quick Start
1) Connect Android device and enable ADB.
2) Start the gateway:

```bash
python gui_agent_forge/server.py --config gui_agent_forge/config/default.yaml
```

The MCP server runs on port `9010` by default. Change via `config/default.yaml`.

## MCP Tools (for Planner)
- `list_devices()`
- `get_state(device_id, detail_level)`
  - `detail_level=lite` skips screenshot/ui_xml
  - `detail_level=full` forces screenshot + ui_xml
- `execute_task(device_id, task, adapter, max_steps, extra_info)`
- `continue_task(device_id, session_id, adapter, reply, task, max_steps)`
- `reset_device(device_id)`
- `send_text(device_id, text, method=adb_keyboard)`
- `keyevent(device_id, keycode)`

## Minimal Calling Example (Planner)
The planner can implement a soft loop using these tools. Example (pseudocode):

```text
devices = list_devices()
device_id = devices[0]

state = get_state(device_id, detail_level="lite")
if has_new_message(state):
    result = execute_task(
        device_id=device_id,
        task="Open the chat app and reply to the latest unread message with a short, friendly response.",
        adapter="gelab",
        max_steps=20
    )
    if result.stop_reason == "INFO_ACTION_NEEDS_REPLY":
        continue_task(
            device_id=device_id,
            session_id=result.session_id,
            adapter="gelab",
            reply="I have completed the verification. Continue.",
            max_steps=10
        )
else:
    execute_task(
        device_id=device_id,
        task="Open the app and continue matching new people.",
        adapter="gelab",
        max_steps=20
    )
```

## Example MCP Requests (JSON)
```json
{"tool":"list_devices","arguments":{}}
```

```json
{"tool":"get_state","arguments":{"device_id":"DEVICE_ID","detail_level":"full"}}
```

```json
{"tool":"execute_task","arguments":{"device_id":"DEVICE_ID","task":"Open the app and enter the inbox.","adapter":"gelab","max_steps":20}}
```

```json
{"tool":"continue_task","arguments":{"device_id":"DEVICE_ID","session_id":"SESSION_ID","adapter":"gelab","reply":"Done. Continue.","max_steps":10}}
```

```json
{"tool":"send_text","arguments":{"device_id":"DEVICE_ID","text":"Hello","method":"adb_keyboard"}}
```

## Adapters
### GELab-Zero (local)
Configured in `config/default.yaml` under `adapters: - name: gelab`.
This adapter **does not use GELab's MCP server**; it calls GELab's internal execution loop directly.

### Open-AutoGLM
Configured as `adapters: - name: open_autoglm`:
- `mode: python` uses the Open-AutoGLM Python API (`PhoneAgent/ModelConfig/AgentConfig`).
- `mode: http` forwards to an HTTP service exposing `/start_task` and `/continue_task`.

## ADB Keyboard
Install and enable ADB Keyboard on the device:
- IME: `com.android.adbkeyboard/.AdbIME`

Gateway internally runs:
```
adb shell ime enable com.android.adbkeyboard/.AdbIME
adb shell ime set com.android.adbkeyboard/.AdbIME
adb shell am broadcast -a ADB_INPUT_TEXT --es msg "..."
```

## Handling "No Notification" Messages
Some apps do not emit notifications when receiving messages. The planner should rely on `get_state` screenshots (and optional `ui_xml`) to detect new messages inside the app UI.

## Configuration
Edit `gui_agent_forge/config/default.yaml` or pass a custom file with `--config`.
Environment variables like `${VAR}` are expanded on load.

## Operational Notes
- Prefer short tasks per call (single app, single goal).
- Use `detail_level=lite` to reduce bandwidth when only checking for changes.
- When notifications are unreliable, increase the use of screenshots and `ui_xml` to detect on-screen changes.

## License
This subproject inherits the repository license unless explicitly overridden.
