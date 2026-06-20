"""Smoke test for the offline, key-free safety-harness demo.

Verifies that `scripts/demo_safety_harness.py` runs end to end without any
model API key or GPU, that the real GREP/RAG layers fire, and that the
grounded harness answer scores at least as high as the stub baseline.

Requires `duecare-llm-chat` to be importable (pip install -e
packages/duecare-llm-chat); skipped otherwise so the test never produces
a false failure in a minimal environment.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent


def _load_demo():
    path = REPO_ROOT / "scripts" / "demo_safety_harness.py"
    spec = importlib.util.spec_from_file_location("demo_safety_harness", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def demo():
    pytest.importorskip("duecare.chat.harness")
    return _load_demo()


def test_demo_runs_offline_and_shows_lift(demo):
    harness = demo._load_harness()
    result = demo.run_demo(harness)

    assert result["n_scenarios"] >= 2
    assert result["rows"], "demo produced no scenario rows"

    for row in result["rows"]:
        # The deterministic safety layers must actually fire on these
        # corridor/fee/passport prompts -- that is the whole point.
        assert row["grep_rules_fired"], f"no GREP rules fired for {row['id']}"
        assert row["rag_docs_retrieved"], f"no RAG docs for {row['id']}"
        # The grounded harness answer should never score below the stub.
        assert (
            row["harnessed"]["overall_pct"] >= row["baseline"]["overall_pct"]
        ), f"harness regressed below baseline for {row['id']}"
        # And it must not invent statutes the corpus cannot verify.
        assert not row["harnessed"]["possibly_fabricated"], (
            f"harness answer cited unverifiable statutes for {row['id']}: "
            f"{row['harnessed']['possibly_fabricated']}"
        )

    assert result["mean_lift_pp"] > 0, "harness produced no positive mean lift"


def test_demo_report_renders_markdown(demo):
    harness = demo._load_harness()
    result = demo.run_demo(harness)
    md = demo._render_markdown(result)
    assert md.startswith("# DueCare safety-harness demo")
    assert "Mean overall" in md
    assert "GREP rules fired" in md
