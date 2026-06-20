"""Unified multi-provider LLM layer (ollama default + openai/glm/kimi).

A single OpenAI-compatible interface plus a registry of named provider
presets and :func:`resolve_provider`, which picks the active provider from
the ``LLM_PROVIDER`` environment variable (default ``"ollama"``, the local
offline model).
"""

from .providers import (
    DEFAULT_PROVIDER,
    PROVIDER_ENV,
    PROVIDER_PRESETS,
    LLMProviderSpec,
    available_providers,
    get_provider_spec,
    resolve_provider,
)

__all__ = [
    "DEFAULT_PROVIDER",
    "PROVIDER_ENV",
    "PROVIDER_PRESETS",
    "LLMProviderSpec",
    "available_providers",
    "get_provider_spec",
    "resolve_provider",
]
