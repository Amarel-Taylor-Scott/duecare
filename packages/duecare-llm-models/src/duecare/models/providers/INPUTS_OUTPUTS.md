# Inputs & Outputs — Multi-Provider LLM Layer

## Reads (inputs)

- `LLM_PROVIDER` env var (selects the provider; default `ollama`)
- Per-provider key env vars: `OPENAI_API_KEY`, `GLM_API_KEY`
  (fallback `ZHIPU_API_KEY`), `KIMI_API_KEY` (fallback `MOONSHOT_API_KEY`)
- Per-provider model-override env vars: `OLLAMA_MODEL`, `OPENAI_MODEL`,
  `GLM_MODEL`, `KIMI_MODEL`
- `duecare.models.openai_compatible_adapter.OpenAICompatibleModel`

## Writes (outputs)

- `resolve_provider()` → a configured `OpenAICompatibleModel`
- `LLMProviderSpec`, `PROVIDER_PRESETS`, `get_provider_spec()`,
  `available_providers()`

## Depends on (other modules)

- `duecare.models.openai_compatible_adapter`

## Contract

The public surface of this module (its stable contract) is the symbols
listed in its `__init__.py` under `__all__`:
`resolve_provider`, `get_provider_spec`, `available_providers`,
`LLMProviderSpec`, `PROVIDER_PRESETS`, `DEFAULT_PROVIDER`, `PROVIDER_ENV`.

Changes that affect any of the above require updating `HIERARCHY.md`
on every dependent module.
