# Purpose — Multi-Provider LLM Layer

> One OpenAI-compatible interface for ollama / openai / glm / kimi

## Long description

A unified, pluggable layer that lets the harness or chat call any
OpenAI-compatible chat backend through a single client. It ships named
presets for `ollama` (the local, offline default), `openai`, `glm`
(Zhipu) and `kimi` (Moonshot), plus `resolve_provider()`, which selects
the active provider from the `LLM_PROVIDER` environment variable
(default `ollama`). All four providers speak the OpenAI chat-completions
wire format, so they are served by the existing
`OpenAICompatibleModel` parameterised by base_url / api_key_env / model.
No secrets live here — every API key is read from the environment at
call time.

## Module id

`duecare.models.providers`

## Kind

adapter

## Status

`complete`

See `STATUS.md` for the TODO list and completion criteria.
