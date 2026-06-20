"""Tests for the unified multi-provider LLM layer.

Unit tests cover provider resolution and that each preset builds the
right base_url / model with the right key + model env wiring (no network
calls). One integration test makes a real Ollama chat completion, guarded
so it only runs when LLM_PROVIDER=ollama and a local server is reachable.
"""

from __future__ import annotations

import os

import pytest
from duecare.core.schemas import ChatMessage
from duecare.models import (
    DEFAULT_PROVIDER,
    PROVIDER_PRESETS,
    available_providers,
    get_provider_spec,
    resolve_provider,
)
from duecare.models.openai_compatible_adapter import OpenAICompatibleModel
from duecare.models.providers import PROVIDER_ENV

# Every env var the layer reads -- cleared per test so the host
# environment can never leak into a unit test.
_ALL_PROVIDER_ENVS = (
    PROVIDER_ENV,
    "OPENAI_API_KEY",
    "OPENAI_MODEL",
    "OLLAMA_API_KEY",
    "OLLAMA_MODEL",
    "GLM_API_KEY",
    "ZHIPU_API_KEY",
    "GLM_MODEL",
    "KIMI_API_KEY",
    "MOONSHOT_API_KEY",
    "KIMI_MODEL",
)


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch):
    for name in _ALL_PROVIDER_ENVS:
        monkeypatch.delenv(name, raising=False)


# ---------------------------------------------------------------------------
# Registry + spec shape
# ---------------------------------------------------------------------------


class TestPresets:
    def test_known_providers(self):
        assert set(available_providers()) == {"ollama", "openai", "glm", "kimi"}

    def test_default_is_ollama(self):
        assert DEFAULT_PROVIDER == "ollama"

    def test_get_provider_spec_is_case_insensitive(self):
        assert get_provider_spec("OLLAMA").name == "ollama"
        assert get_provider_spec("  Kimi ").name == "kimi"

    def test_unknown_provider_raises(self):
        with pytest.raises(KeyError, match="Unknown LLM provider"):
            get_provider_spec("does-not-exist")

    @pytest.mark.parametrize(
        ("provider", "base_url"),
        [
            ("ollama", "http://localhost:11434/v1"),
            ("openai", "https://api.openai.com/v1"),
            ("glm", "https://open.bigmodel.cn/api/paas/v4"),
            ("kimi", "https://api.moonshot.cn/v1"),
        ],
    )
    def test_preset_base_urls(self, provider, base_url):
        assert PROVIDER_PRESETS[provider].base_url == base_url

    @pytest.mark.parametrize(
        ("provider", "key_env", "fallback"),
        [
            ("ollama", "OLLAMA_API_KEY", None),
            ("openai", "OPENAI_API_KEY", None),
            ("glm", "GLM_API_KEY", "ZHIPU_API_KEY"),
            ("kimi", "KIMI_API_KEY", "MOONSHOT_API_KEY"),
        ],
    )
    def test_preset_key_env_wiring(self, provider, key_env, fallback):
        spec = PROVIDER_PRESETS[provider]
        assert spec.api_key_env == key_env
        assert spec.api_key_env_fallback == fallback

    def test_only_ollama_has_a_default_key(self):
        # The keyless-local default must never be set on a real provider.
        assert PROVIDER_PRESETS["ollama"].api_key_default == "ollama"
        for name in ("openai", "glm", "kimi"):
            assert PROVIDER_PRESETS[name].api_key_default is None


# ---------------------------------------------------------------------------
# Resolution
# ---------------------------------------------------------------------------


class TestResolution:
    def test_default_when_unset(self):
        model = resolve_provider()
        assert isinstance(model, OpenAICompatibleModel)
        assert model.base_url == "http://localhost:11434/v1"
        assert model.model_id == "batiai/gemma4-e2b:q4"

    def test_env_selects_provider(self, monkeypatch):
        monkeypatch.setenv(PROVIDER_ENV, "openai")
        model = resolve_provider()
        assert model.base_url == "https://api.openai.com/v1"
        assert model.model_id == "gpt-4o-mini"

    def test_explicit_arg_overrides_env(self, monkeypatch):
        monkeypatch.setenv(PROVIDER_ENV, "openai")
        model = resolve_provider("kimi")
        assert model.base_url == "https://api.moonshot.cn/v1"

    def test_unknown_env_raises(self, monkeypatch):
        monkeypatch.setenv(PROVIDER_ENV, "nope")
        with pytest.raises(KeyError):
            resolve_provider()

    def test_resolved_model_built_is_openai_compatible(self):
        for name in available_providers():
            model = resolve_provider(name)
            assert isinstance(model, OpenAICompatibleModel)
            assert model.provider == "openai_compatible"


# ---------------------------------------------------------------------------
# Model selection (explicit arg > model env > default)
# ---------------------------------------------------------------------------


class TestModelSelection:
    def test_explicit_model_arg_wins(self):
        model = resolve_provider("ollama", model="llama3.3:latest")
        assert model.model_id == "llama3.3:latest"

    @pytest.mark.parametrize(
        ("provider", "model_env", "expected"),
        [
            ("glm", "GLM_MODEL", "glm-4-plus"),
            ("kimi", "KIMI_MODEL", "moonshot-v1-32k"),
            ("openai", "OPENAI_MODEL", "gpt-4o"),
            ("ollama", "OLLAMA_MODEL", "gemma4:e4b"),
        ],
    )
    def test_model_env_override(self, monkeypatch, provider, model_env, expected):
        monkeypatch.setenv(model_env, expected)
        model = resolve_provider(provider)
        assert model.model_id == expected


# ---------------------------------------------------------------------------
# Key resolution on the built client (no network -- inspects _api_key()).
# ---------------------------------------------------------------------------


class TestKeyResolution:
    def test_ollama_works_without_any_key(self):
        # Offline-by-default: the keyless local server needs no env var.
        model = resolve_provider("ollama")
        assert model._api_key() == "ollama"

    def test_openai_requires_key(self):
        model = resolve_provider("openai")
        with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
            model._api_key()

    def test_glm_reads_primary_then_fallback(self, monkeypatch):
        model = resolve_provider("glm")
        with pytest.raises(RuntimeError, match="GLM_API_KEY"):
            model._api_key()
        monkeypatch.setenv("ZHIPU_API_KEY", "zhipu-secret")
        assert model._api_key() == "zhipu-secret"
        monkeypatch.setenv("GLM_API_KEY", "glm-secret")
        # Primary wins over fallback.
        assert model._api_key() == "glm-secret"

    def test_kimi_reads_primary_then_fallback(self, monkeypatch):
        model = resolve_provider("kimi")
        monkeypatch.setenv("MOONSHOT_API_KEY", "moonshot-secret")
        assert model._api_key() == "moonshot-secret"
        monkeypatch.setenv("KIMI_API_KEY", "kimi-secret")
        assert model._api_key() == "kimi-secret"


# ---------------------------------------------------------------------------
# Generation with the network mocked -- proves the unified layer sends the
# right model + base_url to the wire for a non-default provider.
# ---------------------------------------------------------------------------


class TestGenerateMocked:
    def test_generate_uses_resolved_model_and_base_url(self, monkeypatch):
        import duecare.models.openai_compatible_adapter.adapter as adapter_mod

        monkeypatch.setenv("GLM_API_KEY", "glm-secret")
        monkeypatch.setenv("GLM_MODEL", "glm-4-plus")

        captured: dict = {}

        class FakeResp:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self):
                import json

                return json.dumps(
                    {
                        "choices": [
                            {
                                "message": {"content": "hi from glm"},
                                "finish_reason": "stop",
                            }
                        ],
                        "usage": {
                            "prompt_tokens": 2,
                            "completion_tokens": 3,
                            "total_tokens": 5,
                        },
                        "model": "glm-4-plus",
                    }
                ).encode("utf-8")

        def fake_urlopen(req, timeout=None):
            captured["url"] = req.full_url
            import json

            captured["body"] = json.loads(req.data.decode("utf-8"))
            captured["auth"] = req.headers.get("Authorization")
            return FakeResp()

        monkeypatch.setattr(adapter_mod.urllib.request, "urlopen", fake_urlopen)

        model = resolve_provider("glm")
        result = model.generate([ChatMessage(role="user", content="hi")])

        assert result.text == "hi from glm"
        assert captured["url"] == (
            "https://open.bigmodel.cn/api/paas/v4/chat/completions"
        )
        assert captured["body"]["model"] == "glm-4-plus"
        assert captured["auth"] == "Bearer glm-secret"


# ---------------------------------------------------------------------------
# Integration: real Ollama call. Guarded so it never breaks the suite when
# offline or in CI -- runs only with LLM_PROVIDER=ollama and a reachable
# local server holding the default model.
# ---------------------------------------------------------------------------


def _ollama_reachable(spec_base_url: str) -> bool:
    import json
    import urllib.error
    import urllib.request

    tags_url = spec_base_url.replace("/v1", "") + "/api/tags"
    try:
        with urllib.request.urlopen(tags_url, timeout=3) as resp:
            json.loads(resp.read().decode("utf-8"))
        return True
    except (urllib.error.URLError, TimeoutError, OSError):
        return False


@pytest.mark.integration
def test_ollama_real_call():
    spec = get_provider_spec("ollama")
    if os.environ.get(PROVIDER_ENV, DEFAULT_PROVIDER) != "ollama":
        pytest.skip("LLM_PROVIDER is not 'ollama'; skipping real Ollama call.")
    if not _ollama_reachable(spec.base_url):
        pytest.skip("No reachable local Ollama server; skipping real call.")

    model = resolve_provider("ollama", timeout=120.0)
    result = model.generate(
        [ChatMessage(role="user", content="Reply with exactly: OLLAMA_OK")],
        max_tokens=16,
        temperature=0.0,
    )
    assert isinstance(result.text, str)
    assert result.text.strip() != ""
    assert result.model_version  # Ollama echoes the served model id.
