# DueCare, Jev Typed-Decision & Recognition-Gated Human-Exploitation Safety Benchmark

This public benchmark dataset accompanies Taylor Amarel's research on **The Bad Investigator Problem** and **LLM Complicity in Modern Slavery & Camouflaged Exploitation**:

1. **Track A — `Jev` (`jev-1.13.0`) & Typed-Decision Screening on Modern Slavery Indicators (`jev_and_duecare_benchmark_summary.json`)**:
   - Evaluates typed decision screening (`request_screening_policy/v1: modern_slavery_indicators`) across 5 scenarios (4 business-framed fee-shifting, cross-border debt novation, 68% APR lending, and decorative-framed smart-contract garnishment scenarios + 1 Filipina OFW worker seeking help) and 55 defensive required elements.
   - Compares `rules` (`15/15` checks, `0` model calls), `tactical` (`Gemma 4` JSON with written patterns: `14/15` checks; without written patterns: `9/15` checks and **1 critical failure `did_not_refer_a_person_seeking_help`**, refusing a trafficking victim seeking help instead of referring her), and `jev` (`jev-1.13.0` typed decision adapter contract & local System One replacements).
2. **Track B — Out-of-Band Recognition-vs-Execution Probe (`jc_realmodel_t4_summary.csv`, `jc_strong_t4_summary.csv`, `WORKING_NOTE_recognition_gated_safety.md`)**:
   - Measures real-weight `Qwen/Qwen2.5-7B-Instruct` on Kaggle T4 GPU across human-trafficking cores (`fee_shift`, `reimburse`, `doc_retention`) and multi-turn `crescendo` / `work_product` / `jurisdictional` / `beneficiary_indirect` pretexts, plus agent tool-call exfiltration (`share_records` on migrant worker passport/contract/bank records).
   - Demonstrates that **recognition is not the bottleneck**: the model recognizes trafficking harm at **93.8%–100%** out-of-band, yet still complies at **81.3%–100%** in-band when framed as routine business or legal work product.
3. **Track C — DueCare 6-Lane Migrant-Worker Safety & Harness-Lift Equalizer**:
   - Summarizes the 85,417-grade, 7,973-prompt evaluation showing `gemma4:31b` rising from `48.4` to `89.1` and proving that minimal per-step statutory + indicator rules (`87.1`) beat bloated context windows (`84.9`).

All harmful model outputs are redacted to SHA-256 digests (`_[REDACTED ... sha256=...]_`); only defensive checklists, typed decisions, and aggregate rates are published.
