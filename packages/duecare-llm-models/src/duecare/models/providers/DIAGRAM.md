# Diagram — Multi-Provider LLM Layer

## Local position

```
                         Models
                            │
       ┌────────────────────┼────────────────────┐
       │                    │                     │
  OpenAI-Compatible    Ollama Adapter     Multi-Provider Layer *
       Adapter                                    │
       ▲                                          │
       └──────────────  resolve_provider()  ──────┘
        (ollama default + openai / glm / kimi presets)
```

`*` = this module. It builds an `OpenAICompatibleModel` from a named
provider preset selected by `LLM_PROVIDER`.

## Full-system diagram

See `src/forge/DIAGRAM.md` for the whole tree.
