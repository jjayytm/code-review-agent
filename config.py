"""
config.py — Configuration and environment variable loading.

All API keys and runtime settings are read from a .env file (or the shell
environment).  Never hardcode secrets here; use .env.example as a template.
"""

import os
from dotenv import load_dotenv

# Load variables from .env (silently ignored if the file does not exist)
load_dotenv()


# ---------------------------------------------------------------------------
# LLM Settings
# ---------------------------------------------------------------------------

LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "anthropic")
"""Which LLM backend to use.  Supported values: 'anthropic', 'openai'."""

LLM_MODEL: str = os.getenv("LLM_MODEL", "claude-haiku-4-5-20251001")
"""
Model identifier sent to the chosen provider.

Anthropic examples : claude-haiku-4-5-20251001  |  claude-sonnet-4-6
OpenAI examples    : gpt-4o-mini               |  gpt-4o
"""

ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
"""Anthropic API key — required when LLM_PROVIDER='anthropic'."""

OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
"""OpenAI API key — required when LLM_PROVIDER='openai'."""


# ---------------------------------------------------------------------------
# Path Settings
# ---------------------------------------------------------------------------

_BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))

MCP_SERVER_SCRIPT: str = os.path.join(_BASE_DIR, "mcp_server.py")
"""Absolute path to the MCP server entry-point script."""

REPORTS_DIR: str = os.path.join(_BASE_DIR, "reports")
"""Directory where markdown review reports are saved."""
