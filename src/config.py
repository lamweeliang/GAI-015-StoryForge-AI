from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = PROJECT_ROOT / ".env"

# Load only local configuration. Values are never printed or sent to the model.
load_dotenv(dotenv_path=ENV_PATH, override=False)


DEFAULT_OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5-mini").strip() or "gpt-5-mini"
DEFAULT_OPENAI_TIMEOUT_SECONDS = float(os.getenv("OPENAI_TIMEOUT_SECONDS", "60"))
DEFAULT_OPENAI_MAX_OUTPUT_TOKENS = int(os.getenv("OPENAI_MAX_OUTPUT_TOKENS", "1400"))
DEFAULT_OPENAI_MAX_RETRIES = int(os.getenv("OPENAI_MAX_RETRIES", "0"))


def configured_openai_model(current_value: object | None = None) -> str:
    """Return the current model selection, repairing a stale blank UI value.

    Streamlit preserves widget state across reruns. After the brief-only UI
    change, an older session could retain an empty model field even though the
    local .env file contained a configured model. Keeping a non-empty manual
    selection is intentional; only a blank or non-string value is repaired.
    """

    if isinstance(current_value, str) and current_value.strip():
        return current_value.strip()
    return DEFAULT_OPENAI_MODEL


def get_openai_api_key() -> str | None:
    value = os.getenv("OPENAI_API_KEY", "").strip()
    return value or None


def openai_key_configured() -> bool:
    return get_openai_api_key() is not None
