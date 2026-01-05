import os
import re
from pathlib import Path
import yaml

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "default.yaml"


def load_config(path: str | None = None) -> dict:
    config_path = path or os.environ.get("GUI_GATEWAY_CONFIG") or str(DEFAULT_CONFIG_PATH)
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    if config is None:
        config = {}
    return _expand_env(config)


def _expand_env(value):
    if isinstance(value, dict):
        return {k: _expand_env(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_expand_env(v) for v in value]
    if isinstance(value, str):
        pattern = re.compile(r"\\$\\{([^}]+)\\}")
        return pattern.sub(lambda m: os.environ.get(m.group(1), m.group(0)), value)
    return value
