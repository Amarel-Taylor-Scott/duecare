# Tests — Multi-Provider LLM Layer

## Run tests for this module only

```bash
# via forge CLI (preferred):
duecare test src/forge/models/providers

# or directly via pytest:
pytest packages/duecare-llm-models/src/duecare/models/providers/tests/ -v
```

## Run tests for this module plus all children

```bash
duecare test src/forge/models/providers --recursive
```

## Test files

- `tests/test_providers.py`

## What each test validates

- Provider resolution from the `LLM_PROVIDER` env var, the explicit
  argument, and the default (`ollama`).
- Each preset (ollama / openai / glm / kimi) builds the right base_url
  and model on the resulting `OpenAICompatibleModel`.
- Per-provider key + model env-var wiring, including GLM/Kimi fallbacks.
- An integration test (`test_ollama_real_call`) that runs ONLY when
  `LLM_PROVIDER=ollama` and a local Ollama server is reachable; it makes
  a real tiny chat completion. It is skipped otherwise so the suite stays
  green offline / in CI.

## Integration tests that pull in this module

Run `duecare dependents src/forge/models/providers` to find modules that
depend on this one; their tests will exercise this module via their own
flows.
