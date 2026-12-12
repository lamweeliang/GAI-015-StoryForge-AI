from __future__ import annotations

import json
import html
import re
from pathlib import Path
from typing import Any

import streamlit as st
import streamlit.components.v1 as components

from src.config import DEFAULT_OPENAI_MODEL, configured_openai_model, openai_key_configured
from src.contracts import GenerationResponse, SourceInput
from src.exports import export_json, export_markdown
from src.input_normalization import normalize_brief_input
from src.pipeline import DEFAULT_PROMPT_VERSION, generate_user_stories
from src.providers.ollama_provider import OllamaProvider


PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_OLLAMA_MODEL = "qwen3:4b-instruct"
DEFAULT_BASE_URL = "http://localhost:11434"
EXAMPLE_PLACEHOLDER = "Choose an example"


st.set_page_config(
    page_title="StoryForge AI",
    page_icon="✦",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    :root {
        --canvas: #FAFAF9;
        --surface: #FFFFFF;
        --text: #18181B;
        --muted: #71717A;
        --accent: #6366F1;
        --border: #E4E4E7;
        --surface-2: #F8F8FA;
        --success: #15803D;
        --error: #B91C1C;
    }
    html, body, [class*="css"] { font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
    body { background: var(--canvas); color: var(--text); }
    .stApp {
        background: var(--canvas);
        color: var(--text);
    }
    #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"],
    [data-testid="stStatusWidget"], [data-testid="stDeployButton"] { display: none !important; }
    header, [data-testid="stHeader"] { background: transparent !important; height: 3rem !important; }
    [data-testid="stAppViewContainer"]::before {
        content: "";
        position: fixed;
        z-index: 0;
        top: 3rem;
        left: 0;
        right: 0;
        border-top: 1px solid var(--border);
        pointer-events: none;
    }
    .block-container {
        max-width: 1020px;
        padding: 3.35rem 0 4.5rem;
    }
    h1, h2, h3, h4, p, label, .stCaption, [data-testid="stWidgetLabel"] { color: var(--text); }
    h1 { letter-spacing: -0.055em; font-weight: 760; font-size: clamp(2rem, 3.05vw, 2.45rem); line-height: 1.08; margin: 1.55rem 0 0.72rem; text-align: center; }
    h2, h3, h4 { letter-spacing: -0.035em; }
    .app-header { position: fixed; z-index: 1001; top: 0; left: max(1.25rem, calc(50% - 720px)); height: 3rem; display: flex; align-items: center; }
    .brand { display: flex; align-items: center; gap: 0.72rem; margin: 0; }
    .brand-mark {
        width: 1.95rem; height: 1.95rem; display: grid; place-items: center;
        color: var(--text);
    }
    .brand-divider { width: 1px; height: 1.35rem; background: var(--border); margin-left: 0.15rem; }
    .brand-copy { display: flex; align-items: baseline; gap: 0.65rem; }
    .brand-name { font-size: 1.08rem; font-weight: 760; letter-spacing: -0.035em; color: var(--text); }
    .brand-description { color: var(--muted); font-size: 0.78rem; font-weight: 500; }
    [data-testid="stPopover"] { position: fixed; z-index: 1002; top: 0.38rem; right: max(1.25rem, calc(50% - 720px)); }
    .subtitle { color: var(--muted); font-size: 1.03rem; line-height: 1.5; margin: 0 auto 1.85rem; max-width: 790px; text-align: center; }
    div[data-baseweb="input"] > div, div[data-baseweb="textarea"] > div, div[data-baseweb="select"] > div {
        background: var(--surface); border: 1px solid var(--border); border-radius: 0.7rem;
        box-shadow: none; transition: border-color 140ms ease, box-shadow 140ms ease;
    }
    div[data-baseweb="input"] > div:focus-within, div[data-baseweb="textarea"] > div:focus-within, div[data-baseweb="select"] > div:focus-within {
        border-color: var(--accent); box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.12);
    }
    div[data-baseweb="input"] input, div[data-baseweb="textarea"] textarea, div[data-baseweb="select"] input { color: var(--text) !important; }
    div[data-baseweb="textarea"] textarea { line-height: 1.55; font-size: 0.98rem; min-height: 6.2rem; }
    div[data-baseweb="textarea"] textarea::placeholder, div[data-baseweb="input"] input::placeholder { color: #A1A1AA; opacity: 1; }
    [data-testid="stTextAreaRootElement"] {
        background: var(--surface) !important; border: 1px solid var(--border) !important;
        border-radius: 0.7rem !important; box-shadow: none !important;
    }
    [data-testid="stTextAreaRootElement"]:focus-within { border-color: var(--accent) !important; box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.12) !important; }
    [data-testid="stTextAreaRootElement"] textarea { background: transparent !important; color: var(--text) !important; }
    [data-testid="stTextAreaRootElement"] textarea::placeholder { color: #A1A1AA !important; opacity: 1 !important; }
    [data-testid="stSelectbox"] [role="group"] {
        background: var(--surface) !important; border: 1px solid var(--border) !important;
        border-radius: 0.7rem !important; box-shadow: none !important;
    }
    [data-testid="stSelectbox"] [role="group"]:focus-within { border-color: var(--accent) !important; box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.12) !important; }
    [data-testid="stSelectbox"] input { background: transparent !important; color: var(--text) !important; }
    [data-testid="stSelectbox"] button { background: transparent !important; color: var(--muted) !important; }
    [data-testid="stBaseButton-secondary"] {
        border-radius: 0.65rem !important; border: 1px solid var(--border) !important;
        background: var(--surface) !important; color: var(--text) !important;
        min-height: 2.45rem !important; box-shadow: none !important;
    }
    [data-testid="stBaseButton-secondary"]:hover { border-color: #C7C7D1 !important; background: var(--surface-2) !important; color: var(--text) !important; }
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stBaseButton-secondary"] { min-width: 2.4rem; }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border: 1px solid var(--border);
        background: var(--surface);
        border-radius: 0.85rem;
        box-shadow: none;
        margin: 0.85rem 0;
        padding: 0;
    }
    [data-testid="stVerticalBlockBorderWrapper"] > div { padding: 0.92rem 1.05rem 0.82rem; }
    [data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stTextAreaRootElement"]) { margin-top: 1.42rem; margin-bottom: 1.92rem; }
    [data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stTextAreaRootElement"]) > div { padding: 0.55rem 1rem 0.78rem; }
    [class*="st-key-input-shell"] {
        border: 1px solid var(--border) !important;
        background: var(--surface) !important;
        border-radius: 0.58rem !important;
        margin: 1.42rem 0 1.92rem !important;
        padding: 0.55rem 1rem 0.78rem !important;
    }
    [class*="st-key-input-shell"] > div { padding: 0 !important; }
    [class*="st-key-input-shell"] { gap: 0 !important; }
    [class*="st-key-input-shell"] > [data-testid="stElementContainer"][class*="st-key-business_brief"] { margin-top: 0.52rem !important; }
    [class*="st-key-input-shell"] > [data-testid="stElementContainer"]:has(.character-count) { margin-top: 0.2rem !important; }
    [class*="st-key-input-shell"] > [data-testid="stLayoutWrapper"]:last-child { margin-top: 0.62rem !important; }
    [class*="st-key-input-shell"] [data-testid="stElementContainer"],
    [class*="st-key-story-card"] [data-testid="stElementContainer"] { margin: 0 !important; padding: 0 !important; }
    [class*="st-key-input-shell"] [data-testid="stMarkdownContainer"] p { margin: 0 !important; }
    [class*="st-key-results-shell"] {
        max-width: 900px !important;
        margin: 0 auto !important;
        gap: 0.5rem !important;
    }
    [class*="st-key-results-shell"] > div { padding: 0 !important; }
    [class*="st-key-story-card"] {
        border: 1px solid var(--border) !important;
        background: var(--surface) !important;
        border-radius: 0.75rem !important;
        margin: 0 0 1rem !important;
        padding: 1.5rem !important;
    }
    [class*="st-key-story-card"] > div { padding: 0 !important; }
    [class*="st-key-story-card"] { gap: 0.75rem !important; }
    div.stButton > button, div.stDownloadButton > button {
        border-radius: 0.52rem; border: 1px solid var(--border);
        background: var(--surface); color: var(--text);
        min-height: 2.28rem; font-weight: 650; font-size: 0.82rem;
        box-shadow: none; transition: background 140ms ease, border-color 140ms ease, color 140ms ease;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover { border-color: #C7C7D1; background: var(--surface-2); color: var(--text); }
    div.stButton > button:focus-visible, div.stDownloadButton > button:focus-visible { outline: 3px solid rgba(99, 102, 241, 0.22); outline-offset: 1px; }
    div.stButton > button[kind="primary"] {
        background: var(--text); border-color: var(--text); color: #FFFFFF;
        min-height: 2.38rem; font-weight: 700; letter-spacing: -0.01em;
    }
    div.stButton > button[kind="primary"]::before { content: "✦"; margin-right: 0.45rem; font-size: 0.8rem; }
    div.stButton > button[kind="primary"]:hover { background: #27272A; border-color: #27272A; color: #FFFFFF; }
    [data-testid="stBaseButton-primary"] { background: var(--text) !important; border-color: var(--text) !important; color: #FFFFFF !important; }
    [data-testid="stBaseButton-primary"] p, [data-testid="stBaseButton-primary"] span, [data-testid="stBaseButton-primary"] div { color: #FFFFFF !important; }
    [data-testid="stBaseButton-primary"]:hover { background: #27272A !important; border-color: #27272A !important; }
    div.st-key-clear_brief button { min-width: 5rem; width: auto; padding: 0; justify-content: flex-start; border-color: transparent !important; background: transparent !important; font-size: 0.82rem; line-height: 1; color: var(--muted); }
    div.st-key-clear_brief button:hover { color: var(--text); background: transparent !important; }
    .clear-label { display: inline-block; color: var(--muted); font-size: 0.82rem; line-height: 2.3rem; }
    .settings-popover { color: var(--text); font-weight: 720; font-size: 0.95rem; }
    .input-label { color: var(--text); font-size: 0.82rem; font-weight: 720; letter-spacing: -0.005em; margin-bottom: 0.28rem; }
    .character-count { color: var(--muted); font-size: 0.72rem; line-height: 1; text-align: right; margin: 0.25rem 0 0.55rem; }
    .story-chevron { display: inline-flex; align-items: center; margin-left: auto; color: var(--muted); }
    .result-actions-spacer { height: 1.05rem; }
    .sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0; }
    .result-heading { color: var(--text); font-size: 1.55rem; font-weight: 500; letter-spacing: -0.035em; line-height: 1.25; margin: 1.55rem 0 0.5rem; }
    .result-subtitle { color: var(--muted); font-size: 1rem; line-height: 1.5; margin: 0 0 0.85rem; }
    .clarification-heading { color: var(--text); font-size: 1.1rem; font-weight: 600; line-height: 1.35; margin: 1.25rem 0 0.35rem; }
    .result-band {
        border: 1px solid var(--border); border-left: 3px solid var(--success); border-radius: 0.65rem;
        background: var(--surface); padding: 0.55rem 0.8rem;
        color: var(--text); margin: 1.55rem 0 0.72rem; font-size: 0.78rem;
    }
    .result-band.mock { border-left-color: var(--accent); background: var(--surface); }
    .result-band.error { border-left-color: var(--error); background: #FFF7F7; }
    .result-label { display: inline-block; color: var(--success); font-size: 0.68rem; font-weight: 800; letter-spacing: 0.09em; margin-right: 0.5rem; }
    .result-band.mock .result-label { color: var(--accent); }
    .result-band.error .result-label { color: var(--error); }
    .story-statement {
        color: var(--text); line-height: 1.7; font-size: 1rem; font-weight: 400; letter-spacing: 0.005em; margin: 0.8rem 0 0;
    }
    .story-statement strong { font-weight: 500; }
    .story-header { display: flex; align-items: center; gap: 0.65rem; min-height: 1.8rem; }
    .story-id { color: var(--accent); font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size: 0.82rem; font-weight: 600; letter-spacing: 0.02em; white-space: nowrap; }
    .story-title { color: var(--text); font-size: 1.25rem; font-weight: 600; letter-spacing: -0.02em; line-height: 1.35; }
    .story-valid { display: none; }
    .story-divider { height: 1px; background: var(--border); margin: 1.15rem 0 0.1rem; }
    .criteria-heading { color: var(--text); font-size: 0.95rem; font-weight: 600; line-height: 1.4; margin: 0.05rem 0 0.15rem; }
    .criterion-block { background: var(--surface-2); border: 1px solid var(--border); border-radius: 0.75rem; padding: 1rem 1.15rem; margin: 0.45rem 0; }
    .criterion-index { color: var(--muted); font-size: 0.75rem; font-weight: 600; letter-spacing: 0.04em; text-transform: uppercase; margin-bottom: 0.65rem; }
    .criterion-row { display: grid; grid-template-columns: 4.4rem minmax(0, 1fr); column-gap: 0.7rem; align-items: start; color: var(--text); font-size: 0.96rem; line-height: 1.7; margin: 0.75rem 0; }
    .criterion-label { font-weight: 600; }
    .criterion-label.given, .criterion-label.when { color: var(--accent); }
    .criterion-label.then { color: var(--success); }
    .question-row { display: grid; grid-template-columns: 2.5rem minmax(0, 1fr); column-gap: 0.55rem; padding: 0.48rem 0; border-bottom: 1px solid var(--border); color: var(--text); font-size: 0.84rem; line-height: 1.42; }
    .question-row:last-child { border-bottom: 0; }
    .question-number { color: var(--accent); font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size: 0.71rem; font-weight: 750; }
    .technical-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.7rem 1rem; margin: 0.35rem 0 0.85rem; }
    .technical-item { color: var(--muted); font-size: 0.76rem; line-height: 1.35; }
    .technical-item strong { display: block; color: var(--text); font-size: 0.68rem; letter-spacing: 0.05em; text-transform: uppercase; margin-bottom: 0.12rem; }
    .actions-label { color: var(--muted); font-size: 0.74rem; margin: 0.75rem 0 0.35rem; }
    .source-line { color: var(--accent); font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size: 0.76rem; }
    [data-testid="stExpander"] { border: 0; border-top: 1px solid var(--border); border-radius: 0; background: transparent; margin-top: 0.85rem; }
    [data-testid="stExpander"] details summary { min-height: 2rem !important; padding: 0.35rem 0 !important; }
    [data-testid="stExpander"] details summary p { margin: 0 !important; font-weight: 400; color: var(--muted); font-size: 0.95rem; }
    [data-testid="stExpander"] details summary:hover { background: transparent; color: var(--text); }
    [data-testid="stAlert"] { border-radius: 0.65rem; border: 1px solid var(--border); box-shadow: none; }
    [data-testid="stAlert"] p { color: var(--text); }
    [data-testid="stCaptionContainer"] p { color: var(--muted); }
    .stDownloadButton button { white-space: nowrap; }
    [data-testid="stPopover"] button { border-color: transparent; background: transparent; color: var(--muted); min-height: 2.25rem; padding: 0 0.45rem; }
    [data-testid="stPopover"] button:hover { border-color: var(--border); background: var(--surface); color: var(--text); }
    [data-baseweb="popover"] { border: 1px solid var(--border); box-shadow: 0 12px 28px rgba(24, 24, 27, 0.08); }
    [data-baseweb="menu"] { background: var(--surface); }
    [data-baseweb="menu"] li { color: var(--text); }
    [data-baseweb="menu"] li:hover { background: var(--surface-2); }
    .stSpinner > div { border-top-color: var(--accent) !important; }
    @media (max-width: 700px) {
        .block-container { padding: 2.95rem 0.85rem 3.4rem; }
        .brand-description { display: none; }
        h1 { font-size: 2rem; margin-top: 1.35rem; }
        .subtitle { font-size: 0.94rem; margin-bottom: 1.35rem; }
        [data-testid="stVerticalBlockBorderWrapper"] > div { padding: 0.9rem 0.85rem 0.8rem; }
        .technical-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        [class*="st-key-story-card"] { padding: 1.15rem !important; margin: 0 0 1rem !important; }
        .story-title { font-size: 1.1rem; }
        .story-valid { font-size: 0.66rem; }
        .criterion-block { padding: 0.9rem 0.95rem; }
        .criterion-row { grid-template-columns: 4rem minmax(0, 1fr); font-size: 0.92rem; }
        .stDownloadButton button, .stButton button { font-size: 0.78rem; }
    }
    @media (max-width: 850px) {
        .brand-description { display: none; }
        [data-testid="stPopover"] { right: 0.85rem; }
        [class*="st-key-input-shell"] div.stButton > button[kind="primary"] { font-size: 0.72rem; padding-left: 0.2rem !important; padding-right: 0.2rem !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def _load_examples() -> dict[str, Any]:
    path = PROJECT_ROOT / "examples" / "test_cases.json"
    return json.loads(path.read_text(encoding="utf-8"))


@st.cache_data(ttl=15, show_spinner=False)
def _ollama_health(base_url: str, model: str) -> tuple[bool, str]:
    try:
        provider = OllamaProvider(model=model, base_url=base_url, timeout_seconds=5)
        return provider.health_check()
    except (ValueError, RuntimeError) as exc:
        return False, str(exc)


def _case_by_id(examples: dict[str, Any], case_id: str) -> dict[str, Any] | None:
    return next((case for case in examples["cases"] if case["id"] == case_id), None)


def _initialize_state() -> None:
    default_provider = "OpenAI" if openai_key_configured() else "Mock mode"
    defaults = {
        "business_brief": "",
        "example_choice": EXAMPLE_PLACEHOLDER,
        "response": None,
        "last_source": None,
        "advanced_provider": default_provider,
        "advanced_openai_model": DEFAULT_OPENAI_MODEL,
        "advanced_ollama_model": DEFAULT_OLLAMA_MODEL,
        "advanced_ollama_base_url": DEFAULT_BASE_URL,
        "advanced_prompt_version": DEFAULT_PROMPT_VERSION,
        "advanced_allow_fallback": False,
        "is_generating": False,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)
    st.session_state["advanced_openai_model"] = configured_openai_model(
        st.session_state.get("advanced_openai_model")
    )


def _apply_scenario(case: dict[str, Any] | None) -> None:
    brief = case["input"].get("business_brief", "") if case else ""
    st.session_state["business_brief"] = brief
    # Example shortcuts intentionally populate only the visible primary brief field.
    st.session_state["response"] = None
    st.session_state["last_source"] = None


def _clear_all() -> None:
    st.session_state["clear_requested"] = True
    st.session_state["response"] = None
    st.session_state["last_source"] = None
    st.session_state["example_choice"] = EXAMPLE_PLACEHOLDER


def _apply_public_example(examples: dict[str, Any]) -> None:
    case_id = {"Gym membership": "AT-001", "E-commerce": "AT-002"}.get(
        st.session_state.get("example_choice", "")
    )
    if case_id:
        _apply_scenario(_case_by_id(examples, case_id))


def _apply_developer_example(examples: dict[str, Any], case_id: str) -> None:
    _apply_scenario(_case_by_id(examples, case_id))
    st.session_state["example_choice"] = EXAMPLE_PLACEHOLDER


def _render_advanced_settings(examples: dict[str, Any]) -> tuple[str, str, str, bool, str]:
    with st.popover("⚙", help="Settings and developer options"):
        st.markdown('<div class="settings-popover">Settings</div>', unsafe_allow_html=True)
        st.caption("Defaults are applied automatically. These controls are for evaluation and troubleshooting.")
        provider_label = st.selectbox(
            "AI provider", ["OpenAI", "Mock mode", "Ollama"], key="advanced_provider",
            help="OpenAI is primary. Mock mode is deterministic local output, not genuine AI inference.",
        )
        prompt_version = st.selectbox(
            "Prompt version", ["1.2", "1.1", "1.0"], key="advanced_prompt_version",
            help="The latest approved prompt is selected by default.",
        )

        if provider_label == "OpenAI":
            model = st.text_input("OpenAI model", key="advanced_openai_model")
            base_url = DEFAULT_BASE_URL
            allow_fallback = st.checkbox(
                "Allow explicit Mock fallback", key="advanced_allow_fallback",
                help="Fallback is opt-in and will be labelled clearly in the result.",
            )
            if openai_key_configured():
                st.success("OpenAI is configured locally.", icon="✅")
            else:
                st.info("No OpenAI key was detected. Choose Mock mode for offline evaluation.")
        elif provider_label == "Ollama":
            model = st.text_input("Ollama model", key="advanced_ollama_model")
            base_url = st.text_input("Ollama base URL", key="advanced_ollama_base_url")
            allow_fallback = st.checkbox(
                "Allow explicit Mock fallback", key="advanced_allow_fallback",
                help="Fallback is opt-in and will be labelled clearly in the result.",
            )
            available, status_message = _ollama_health(base_url, model)
            if available:
                st.success("Ollama is available.", icon="✅")
            else:
                st.caption("Ollama status: " + status_message)
        else:
            model = "deterministic-mock"
            base_url = DEFAULT_BASE_URL
            allow_fallback = False
            st.info("Mock mode is deterministic local output, not genuine AI inference.")

        st.divider()
        st.caption("Developer scenarios")
        developer_columns = st.columns(2, gap="small")
        with developer_columns[0]:
            st.button(
                "Incomplete booking",
                key="developer_incomplete_booking",
                use_container_width=True,
                on_click=_apply_developer_example,
                args=(examples, "AT-003"),
            )
        with developer_columns[1]:
            st.button(
                "Prompt injection",
                key="developer_prompt_injection",
                use_container_width=True,
                on_click=_apply_developer_example,
                args=(examples, "AT-005"),
            )

        provider_mode = {"OpenAI": "openai", "Mock mode": "mock", "Ollama": "ollama"}[provider_label]
        return provider_mode, model, base_url, allow_fallback, prompt_version


def _friendly_error(response: GenerationResponse) -> str:
    code = response.errors[0].code if response.errors else ""
    if code == "INVALID_MODEL":
        return "The selected AI provider has no model configured. Open Settings and enter a model name, then try again."
    if code == "OPENAI_API_KEY_MISSING":
        return "The AI service is not configured locally. Choose Mock mode in Advanced settings or add your key to the local .env file."
    if code in {"OPENAI_CONNECTION_ERROR", "PROVIDER_UNAVAILABLE", "OLLAMA_UNAVAILABLE"}:
        return "The AI service is temporarily unavailable. Please try again."
    if code in {"OPENAI_TIMEOUT", "PROVIDER_TIMEOUT"}:
        return "The AI service took too long to respond. Please try again."
    if code in {"OPENAI_RATE_LIMITED", "RATE_LIMITED"}:
        return "The AI service is busy right now. Please wait a moment and try again."
    if code in {"OPENAI_AUTHENTICATION_ERROR", "OPENAI_INSUFFICIENT_CREDITS"}:
        return "The AI service could not authorize this request. Check the local account configuration."
    if code in {"PROVIDER_INVALID_JSON", "OPENAI_INVALID_STRUCTURED_OUTPUT", "OUTPUT_SCHEMA_INVALID"}:
        return "The generated response could not be validated. Please try again."
    if code == "EMPTY_INPUT":
        return "Please enter a business brief."
    if code == "INVALID_INPUT":
        return "That input is not a valid business brief. Please enter the requirements as plain text."
    if response.status.value == "rejected":
        return "The request could not be safely used. Please clarify the fictional requirements and try again."
    return "The generation could not be completed. Please try again."


def _result_band(response: GenerationResponse) -> None:
    if response.generation.is_mock:
        label = "MOCK RESULT"
        message = "This is deterministic local output for offline evaluation — not genuine AI inference."
        band_class = "mock"
    elif response.generation.provider == "openai":
        label = "OPENAI RESULT"
        message = "These user stories were generated by the configured OpenAI model and validated locally."
        band_class = ""
    else:
        label = "OLLAMA RESULT"
        message = "These user stories were generated by the configured local Ollama model and validated locally."
        band_class = ""

    if response.status.value == "needs_clarification":
        label = "MORE INFORMATION NEEDED"
        message = "We need a little more information to generate accurate user stories."
    elif response.status.value == "rejected":
        label = "NOT GENERATED"
        message = _friendly_error(response)
        band_class = "error"
    elif response.status.value == "error":
        label = "TRY AGAIN"
        message = _friendly_error(response)
        band_class = "error"

    st.markdown(
        f'<div class="result-band {band_class}"><span class="result-label">{label}</span>{message}</div>',
        unsafe_allow_html=True,
    )


def _source_value(source: SourceInput, source_ref: str) -> str | None:
    if "[" not in source_ref:
        value = getattr(source, source_ref, None)
        return value if isinstance(value, str) else None
    field_name, index_text = source_ref[:-1].split("[", 1)
    values = getattr(source, field_name, None)
    if not isinstance(values, list):
        return None
    index = int(index_text)
    if index < 0 or index >= len(values):
        return None
    return str(values[index])


def _render_source_evidence(source: SourceInput | None, refs: list[str]) -> None:
    if source is None:
        st.caption("Source details are not available for this result.")
        return
    for source_ref in refs:
        value = _source_value(source, source_ref)
        if value is not None:
            st.caption(source_ref)
            st.write(value)


def _safe_text(value: Any) -> str:
    """Escape model or source text before placing it in a styled HTML fragment."""
    return html.escape(str(value), quote=True)


def _story_copy_text(story: Any) -> str:
    lines = [
        f"{story.id} — {story.title}",
        f"As a {story.as_a}, I want {story.i_want}, so that {story.so_that}.",
        "",
    ]
    for index, criterion in enumerate(story.acceptance_criteria, start=1):
        lines.extend([
            f"Scenario {index}",
            f"Given: {criterion.given}",
            f"When: {criterion.when}",
            f"Then: {criterion.then}",
            "",
        ])
    return "\n".join(lines).strip()


def _copy_button(value: str, label: str, component_key: str) -> None:
    """Render a self-contained clipboard button without treating value as HTML."""
    payload = json.dumps(value, ensure_ascii=False).replace("</", "<\\/")
    safe_key = "".join(char if char.isalnum() else "-" for char in component_key)
    button_text = _safe_text(label)
    components.html(
        f"""
        <style>
          html, body {{ margin: 0; padding: 0; background: transparent; }}
          body {{ display: flex; justify-content: flex-end; align-items: center; height: 36px; font-family: Inter, ui-sans-serif, system-ui, sans-serif; }}
          button {{ display: inline-flex; align-items: center; justify-content: center; gap: 6px; height: 32px; padding: 0 9px; border: 1px solid #E4E4E7; border-radius: 7px; background: #FFFFFF; color: #18181B; font: 650 12px/1 Inter, ui-sans-serif, system-ui, sans-serif; cursor: pointer; }}
          button:hover {{ border-color: #C7C7D1; background: #F8F8FA; }}
          svg {{ width: 14px; height: 14px; }}
        </style>
        <button id="copy-{safe_key}" type="button" aria-label="{button_text}">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="11" height="11" rx="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>
          <span>{button_text}</span>
        </button>
        <script>
          const value = {payload};
          const button = document.getElementById("copy-{safe_key}");
          button.addEventListener("click", async () => {{
            try {{
              await navigator.clipboard.writeText(value);
            }} catch (error) {{
              const area = document.createElement("textarea");
              area.value = value;
              area.style.position = "fixed";
              area.style.opacity = "0";
              document.body.appendChild(area);
              area.select();
              document.execCommand("copy");
              area.remove();
            }}
            const label = button.querySelector("span");
            label.textContent = "Copied";
            window.setTimeout(() => {{ label.textContent = {json.dumps(label)}; }}, 1400);
          }});
        </script>
        """,
        height=36,
        scrolling=False,
    )


def _display_story_id(story_id: str) -> str:
    """Keep story identifiers compact and visually consistent without changing data."""

    match = re.fullmatch(r"US-(\d+)", story_id.strip(), flags=re.IGNORECASE)
    if match:
        return f"US-{int(match.group(1)):03d}"
    return story_id


def _render_story(story: Any, source: SourceInput | None) -> None:
    with st.container(border=True, key=f"story-card-{_display_story_id(story.id)}"):
        st.markdown(
            f'<div class="story-header"><span class="story-id">{_safe_text(_display_story_id(story.id))}</span>'
            f'<span class="story-title">{_safe_text(story.title)}</span>'
            '<span class="story-valid" title="Validated against the output contract">'
            '<svg viewBox="0 0 20 20" width="13" height="13" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            '<path d="m4 10 3.5 3.5L16 5.5"></path></svg>Validated</span>'
            '<span class="story-chevron" aria-hidden="true">'
            '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" '
            'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="m5.5 7.5 4.5 4.5 4.5-4.5"></path></svg></span></div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            f'<div class="story-statement">As a <strong>{_safe_text(story.as_a)}</strong>, '
            f'I want <strong>{_safe_text(story.i_want)}</strong>, so that '
            f'<strong>{_safe_text(story.so_that)}</strong>.</div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="story-divider"></div>', unsafe_allow_html=True)
        st.markdown('<div class="criteria-heading">Acceptance criteria</div>', unsafe_allow_html=True)
        for index, criterion in enumerate(story.acceptance_criteria, start=1):
            scenario_label = (
                f'<div class="criterion-index">Scenario {index:02d}</div>'
                if len(story.acceptance_criteria) > 1 else ""
            )
            st.markdown(
                f'<div class="criterion-block">{scenario_label}'
                f'<div class="criterion-row"><span class="criterion-label given">Given</span><span>{_safe_text(criterion.given)}</span></div>'
                f'<div class="criterion-row"><span class="criterion-label when">When</span><span>{_safe_text(criterion.when)}</span></div>'
                f'<div class="criterion-row"><span class="criterion-label then">Then</span><span>{_safe_text(criterion.then)}</span></div></div>',
                unsafe_allow_html=True,
            )
        evidence_refs = list(dict.fromkeys(
            [*story.source_refs, *(ref for criterion in story.acceptance_criteria for ref in criterion.source_refs)]
        ))
        with st.expander(f"Source evidence ({len(evidence_refs)})", expanded=False):
            _render_source_evidence(source, evidence_refs)


def _render_technical_details(response: GenerationResponse) -> None:
    with st.expander("Developer details"):
        usage = response.generation.usage
        token_text = str(usage.total_tokens) if usage else "Not available"
        duration_text = f"{response.generation.duration_ms} ms" if response.generation.duration_ms is not None else "Not available"
        cost_text = f"USD {response.generation.estimated_cost_usd:.6f}" if response.generation.estimated_cost_usd is not None else "Not available"
        technical_values = [
            ("Provider", response.generation.provider),
            ("Model", response.generation.model or "n/a"),
            ("Prompt", response.generation.prompt_version),
            ("Tokens", token_text),
            ("Duration", duration_text),
            ("Cost", cost_text),
            ("Status", response.status.value),
        ]
        technical_html = "<div class=\"technical-grid\">"
        for label, value in technical_values:
            technical_html += (
                f'<div class="technical-item"><strong>{_safe_text(label)}</strong>'
                f'{_safe_text(value)}</div>'
            )
        technical_html += "</div>"
        st.markdown(technical_html, unsafe_allow_html=True)
        with st.expander("Raw JSON"):
            st.code(export_json(response), language="json")


def _render_results(response: GenerationResponse, source: SourceInput | None) -> None:
    if not (response.status.value == "success" and response.stories):
        _result_band(response)

    if response.stories:
        criteria_count = sum(len(story.acceptance_criteria) for story in response.stories)
        st.markdown('<div class="result-heading">Generated user stories</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="result-subtitle">{len(response.stories)} stories · {criteria_count} acceptance criteria</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<span class="sr-only">Generated {len(response.stories)} stories with {criteria_count} testable acceptance criteria.</span>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="result-actions-spacer"></div>', unsafe_allow_html=True)
        spacer_col, copy_col, markdown_col, json_col = st.columns([4.35, 1.05, 1.35, 1.2], gap="small")
        with copy_col:
            _copy_button("\n\n".join(_story_copy_text(story) for story in response.stories), "Copy all", "all-stories")
        with markdown_col:
            st.download_button("Download Markdown", data=export_markdown(response, source), file_name="gai-015-user-stories.md", mime="text/markdown", use_container_width=True)
        with json_col:
            st.download_button("Download JSON", data=export_json(response), file_name="gai-015-user-stories.json", mime="application/json", use_container_width=True)
        for story in response.stories:
            _render_story(story, source)

    if response.open_questions:
        st.markdown(
            f'<div class="clarification-heading">Questions to clarify ({len(response.open_questions)})</div>',
            unsafe_allow_html=True,
        )
        st.caption("Answer these questions before generating accurate stories.")
        for index, question in enumerate(response.open_questions, start=1):
            st.markdown(
                f'<div class="question-row"><span class="question-number">Q{index:02d}</span>'
                f'<span>{_safe_text(question.question)}<br><small>{_safe_text(question.why_needed)}</small></span></div>',
                unsafe_allow_html=True,
            )

    if response.uncertainties or response.warnings or response.errors:
        with st.expander("Review notes", expanded=False):
            for uncertainty in response.uncertainties:
                st.markdown(
                    f'<div class="question-row"><span class="question-number">Note</span>'
                    f'<span>{_safe_text(uncertainty.text)}<br><small>Impact: {_safe_text(uncertainty.impact)}</small></span></div>',
                    unsafe_allow_html=True,
                )
            for warning in response.warnings:
                st.markdown(
                    f'<div class="question-row"><span class="question-number">Warn</span>'
                    f'<span>{_safe_text(warning.message)}</span></div>',
                    unsafe_allow_html=True,
                )
            for error in response.errors:
                st.markdown(
                    f'<div class="question-row"><span class="question-number">Error</span>'
                    f'<span>{_safe_text(error.message)}</span></div>',
                    unsafe_allow_html=True,
                )

    _render_technical_details(response)


def main() -> None:
    _initialize_state()
    examples = _load_examples()

    header_columns = st.columns([8.5, 1], gap="small", vertical_alignment="center")
    with header_columns[0]:
        st.markdown(
            '<div class="app-header"><div class="brand"><span class="brand-mark" aria-hidden="true">'
            '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" '
            'stroke-width="1.8" stroke-linejoin="round"><path d="m12 2 8 4.5v9L12 20l-8-4.5v-9L12 2Z"></path>'
            '<path d="m4.4 6.6 7.6 4.3 7.6-4.3M12 10.9V20"></path></svg></span><span class="brand-divider"></span>'
            '<span class="brand-copy"><span class="brand-name">StoryForge</span>'
            '<span class="brand-description">AI user-story generator for product teams</span></span></div></div>',
            unsafe_allow_html=True,
        )
    with header_columns[1]:
        provider_mode, model, base_url, allow_fallback, prompt_version = _render_advanced_settings(examples)

    if st.session_state.pop("clear_requested", False):
        st.session_state["business_brief"] = ""

    st.markdown('<h1>Great software starts with clear requirements.</h1>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle">Transform your business ideas into actionable user stories and testable acceptance criteria.</div>',
        unsafe_allow_html=True,
    )

    with st.container(border=True, key="input-shell"):
        input_header = st.columns([5.2, 1.05], gap="small", vertical_alignment="center")
        with input_header[0]:
            st.markdown('<div class="input-label">Business brief</div>', unsafe_allow_html=True)
        with input_header[1]:
            st.selectbox(
                "Try an example",
                [EXAMPLE_PLACEHOLDER, "Gym membership", "E-commerce"],
                key="example_choice",
                on_change=_apply_public_example,
                args=(examples,),
                label_visibility="collapsed",
            )
        st.text_area(
            "Business brief", key="business_brief", height=102, label_visibility="collapsed",
            placeholder="Describe what you’re building, the problem it solves, and who it’s for...",
            help="Use fictional or synthetic requirements only. The brief is treated as untrusted source data.",
        )
        character_count = len(st.session_state.get("business_brief", ""))
        st.markdown(f'<div class="character-count">{character_count:,} / 10,000</div>', unsafe_allow_html=True)

        input_tools = st.columns([4.65, 1.15], gap="small", vertical_alignment="bottom")
        with input_tools[0]:
            st.button("⊗  Clear", key="clear_brief", help="Clear input", on_click=_clear_all)
        with input_tools[1]:
            submitted = st.button(
                "Generate Stories", type="primary", use_container_width=True,
                disabled=st.session_state.get("is_generating", False),
            )

    if submitted:
        if not st.session_state.business_brief.strip():
            # A failed submission must not leave a previous successful response
            # visible. The empty-input message should describe this request only.
            st.session_state.response = None
            st.session_state.last_source = None
            st.error("Please describe what you would like to build.")
        else:
            # The UI intentionally supplies only the visible brief. The normalizer
            # derives explicit roles, outcomes and constraints for the compatible
            # backend contract without adding hidden user-entered context.
            raw_input = normalize_brief_input({
                "business_brief": st.session_state.business_brief,
                "project_name": "",
                "domain": "",
                "target_users": [],
                "desired_outcomes": [],
                "known_constraints": [],
            })
            st.session_state["is_generating"] = True
            try:
                with st.spinner("Generating stories..."):
                    response = generate_user_stories(
                        raw_input, provider_mode=provider_mode, model=model, base_url=base_url,
                        allow_mock_fallback=allow_fallback, prompt_version=prompt_version,
                    )
            finally:
                st.session_state["is_generating"] = False
            st.session_state.response = response
            st.session_state.last_source = raw_input

    response = st.session_state.get("response")
    source_data = st.session_state.get("last_source")
    source = None
    if source_data:
        try:
            source = SourceInput.model_validate(source_data)
        except Exception:
            source = None

    if response is not None:
        with st.container(key="results-shell"):
            _render_results(response, source)


if __name__ == "__main__":
    main()
