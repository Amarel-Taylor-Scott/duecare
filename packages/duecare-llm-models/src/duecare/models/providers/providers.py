"""Unified, pluggable multi-provider LLM layer.

One interface for every OpenAI-compatible chat backend DueCare talks to:

- ``ollama`` (DEFAULT): a local Ollama server, which exposes an
  OpenAI-compatible API at ``http://localhost:11434/v1``. Works fully
  offline -- no API key required (Ollama accepts any non-empty string,
  so a non-secret literal ``"ollama"`` is used).
- ``openai``: the standard OpenAI chat API; key from ``OPENAI_API_KEY``.
- ``glm`` (Zhipu): OpenAI-compatible at ``https://open.bigmodel.cn/api/paas/v4``;
  key from ``GLM_API_KEY`` (fallback ``ZHIPU_API_KEY``).
- ``kimi`` (Moonshot): OpenAI-compatible at ``https://api.moonshot.cn/v1``;
  key from ``KIMI_API_KEY`` (fallback ``MOONSHOT_API_KEY``).

Because all four speak the OpenAI chat-completions wire format, they are
served by a single client -- the existing
:class:`duecare.models.openai_compatible_adapter.OpenAICompatibleModel`
-- parameterised by ``base_url`` / ``api_key_env`` / ``model``. This module
adds a small registry of named presets plus :func:`resolve_provider`, which
picks a provider from the ``LLM_PROVIDER`` environment variable (default
``"ollama"``).

No secrets live here. Every key is read from the environment at call time.

The existing Anthropic / Google / HF / local-runtime adapters are untouched;
this layer sits alongside them for the OpenAI-compatible chat path.
"""

from __future__ import annotations

import os

from duecare.models.openai_compatible_adapter import OpenAICompatibleModel
from pydantic import BaseModel, ConfigDict, Field

# Default provider when LLM_PROVIDER is unset -- the local, offline model.
DEFAULT_PROVIDER = "ollama"

# Environment variable that selects the active provider.
PROVIDER_ENV = "LLM_PROVIDER"


class LLMProviderSpec(BaseModel):
    """A named preset for one OpenAI-compatible chat provider.

    A spec is a pure description: it carries no secret, only the
    ``base_url``, the *names* of the environment variables that hold the
    API key, and the default model. :meth:`build` turns the spec into a
    live :class:`OpenAICompatibleModel`.
    """

    model_config = ConfigDict(frozen=True)

    name: str = Field(description="Stable provider id, e.g. 'ollama'.")
    base_url: str = Field(description="OpenAI-compatible base URL (ends in a versioned path).")
    api_key_env: str = Field(description="Primary env var holding the API key.")
    api_key_env_fallback: str | None = Field(
        default=None,
        description="Optional secondary env var checked if the primary is unset.",
    )
    api_key_default: str | None = Field(
        default=None,
        description=(
            "Non-secret literal key used only for keyless local servers "
            "(Ollama). NEVER set this to a real provider secret."
        ),
    )
    default_model: str = Field(description="Model id used when none is supplied.")
    model_env: str | None = Field(
        default=None,
        description="Optional env var that overrides default_model.",
    )
    display_name: str = Field(description="Human-readable label.")

    def resolved_model(self, model: str | None = None) -> str:
        """Resolve the model id: explicit arg > model_env > default_model."""
        if model:
            return model
        if self.model_env:
            env_model = os.environ.get(self.model_env)
            if env_model:
                return env_model
        return self.default_model

    def build(
        self,
        model: str | None = None,
        *,
        timeout: float = 120.0,
    ) -> OpenAICompatibleModel:
        """Construct the OpenAI-compatible client for this provider.

        Args:
            model: Override the resolved model id.
            timeout: Per-request timeout in seconds.

        Returns:
            A configured :class:`OpenAICompatibleModel`. No network call is
            made and no API key is read until ``.generate()`` runs.
        """
        return OpenAICompatibleModel(
            model_id=self.resolved_model(model),
            base_url=self.base_url,
            api_key_env=self.api_key_env,
            api_key_env_fallback=self.api_key_env_fallback,
            api_key_default=self.api_key_default,
            display_name=self.display_name,
            timeout=timeout,
        )


# ---------------------------------------------------------------------------
# Provider presets
# ---------------------------------------------------------------------------
#
# Model strings are overridable via env and are NOT asserted to exist on any
# remote service. GLM/Kimi defaults are sensible current chat-model strings;
# set GLM_MODEL / KIMI_MODEL to pin a specific version.

PROVIDER_PRESETS: dict[str, LLMProviderSpec] = {
    "ollama": LLMProviderSpec(
        name="ollama",
        base_url="http://localhost:11434/v1",
        api_key_env="OLLAMA_API_KEY",
        # Ollama ignores the key but requires a non-empty string. This
        # literal is a placeholder, not a secret.
        api_key_default="ollama",
        default_model="batiai/gemma4-e2b:q4",
        model_env="OLLAMA_MODEL",
        display_name="Ollama (local)",
    ),
    "openai": LLMProviderSpec(
        name="openai",
        base_url="https://api.openai.com/v1",
        api_key_env="OPENAI_API_KEY",
        default_model="gpt-4o-mini",
        model_env="OPENAI_MODEL",
        display_name="OpenAI",
    ),
    "glm": LLMProviderSpec(
        name="glm",
        base_url="https://open.bigmodel.cn/api/paas/v4",
        api_key_env="GLM_API_KEY",
        api_key_env_fallback="ZHIPU_API_KEY",
        default_model="glm-4-flash",
        model_env="GLM_MODEL",
        display_name="GLM (Zhipu)",
    ),
    "kimi": LLMProviderSpec(
        name="kimi",
        base_url="https://api.moonshot.cn/v1",
        api_key_env="KIMI_API_KEY",
        api_key_env_fallback="MOONSHOT_API_KEY",
        default_model="moonshot-v1-8k",
        model_env="KIMI_MODEL",
        display_name="Kimi (Moonshot)",
    ),
}


def available_providers() -> list[str]:
    """Return the sorted list of known provider ids."""
    return sorted(PROVIDER_PRESETS.keys())


def get_provider_spec(name: str) -> LLMProviderSpec:
    """Look up a provider preset by id.

    Args:
        name: Provider id (case-insensitive), e.g. ``"ollama"``.

    Returns:
        The matching :class:`LLMProviderSpec`.

    Raises:
        KeyError: If ``name`` is not a known provider.
    """
    key = name.strip().lower()
    if key not in PROVIDER_PRESETS:
        known = ", ".join(available_providers())
        raise KeyError(f"Unknown LLM provider {name!r}. Known: {known}.")
    return PROVIDER_PRESETS[key]


def resolve_provider(
    provider: str | None = None,
    *,
    model: str | None = None,
    timeout: float = 120.0,
) -> OpenAICompatibleModel:
    """Resolve and build the active LLM provider.

    Selection order for the provider id:

    1. The explicit ``provider`` argument.
    2. The ``LLM_PROVIDER`` environment variable.
    3. :data:`DEFAULT_PROVIDER` (``"ollama"`` -- the local, offline model).

    Args:
        provider: Explicit provider id; overrides the environment.
        model: Override the provider's resolved model id.
        timeout: Per-request timeout in seconds.

    Returns:
        A ready-to-use :class:`OpenAICompatibleModel`.

    Raises:
        KeyError: If the selected provider id is unknown.
    """
    name = provider or os.environ.get(PROVIDER_ENV) or DEFAULT_PROVIDER
    spec = get_provider_spec(name)
    return spec.build(model=model, timeout=timeout)
