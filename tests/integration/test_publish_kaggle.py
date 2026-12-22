"""Integration tests for scripts/publish_kaggle.py.

These tests prove the orchestrator's logic works without needing real
Kaggle credentials by exercising --dry-run mode and by isolating the
auth-check path.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "publish_kaggle.py"
KERNELS_DIR = REPO_ROOT / "kaggle"
MODEL_DIR = KERNELS_DIR / "models" / "duecare_safety_harness"
ACTIVE_KERNELS = (
    "01-duecare-exploration-workbench",
    "02-live-demo",
    "A-00-omni-experiment-workbench",
)

needs_model_bundle = pytest.mark.skipif(
    not MODEL_DIR.exists(),
    reason="the model bundle is not shipped in this repository",
)


def _run(*args: str, env_overrides: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    import os

    env = os.environ.copy()
    if env_overrides:
        env.update(env_overrides)
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        check=False,
        env=env,
        cwd=str(REPO_ROOT),
    )


class TestCLI:
    def test_help(self):
        result = _run("--help")
        assert result.returncode == 0
        for cmd in (
            "auth-check",
            "push-notebooks",
            "status-notebooks",
            "publish-dataset",
            "publish-model",
            "publish-all",
        ):
            assert cmd in result.stdout

    def test_missing_subcommand_errors(self):
        result = _run()
        # argparse exits non-zero when required subcommand is missing
        assert result.returncode != 0


class TestDryRun:
    def test_push_notebooks_dry_run(self):
        result = _run("--dry-run", "push-notebooks")
        # Succeeds even without credentials because every run is a no-op print.
        assert result.returncode == 0, result.stderr
        assert f"# push-notebooks ({len(ACTIVE_KERNELS)} kernels)" in result.stdout
        assert result.stdout.count("kernels push") == len(ACTIVE_KERNELS)
        for kernel in ACTIVE_KERNELS:
            assert kernel in result.stdout, f"missing kernel {kernel} in dry-run output"

    def test_publish_dataset_dry_run(self):
        result = _run("--dry-run", "publish-dataset")
        assert result.returncode == 0, result.stderr
        assert "shared-datasets" in result.stdout
        assert "eval-results" in result.stdout

    @needs_model_bundle
    def test_publish_model_dry_run(self):
        result = _run("--dry-run", "publish-model")
        assert result.returncode == 0, result.stderr
        assert "models" in result.stdout
        assert "duecare_safety_harness" in result.stdout

    @needs_model_bundle
    def test_publish_all_dry_run(self):
        result = _run("--dry-run", "publish-all")
        # publish-all runs auth-check, which in dry-run returns 0 regardless
        assert result.returncode == 0, result.stderr
        assert f"# push-notebooks ({len(ACTIVE_KERNELS)} kernels)" in result.stdout

    def test_push_notebooks_dry_run_limit_and_ids(self):
        result = _run("--dry-run", "push-notebooks", "--ids", *ACTIVE_KERNELS[:2], "--limit", "1")
        assert result.returncode == 0, result.stderr
        assert "# push-notebooks (1 kernels)" in result.stdout
        assert ACTIVE_KERNELS[0] in result.stdout
        assert ACTIVE_KERNELS[1] not in result.stdout

    def test_status_notebooks_without_creds_fails_fast(self, tmp_path: Path):
        result = _run(
            "status-notebooks",
            "--limit",
            "1",
            env_overrides={
                "HOME": str(tmp_path),
                "USERPROFILE": str(tmp_path),
                "KAGGLE_API_TOKEN": "",
                "KAGGLE_USERNAME": "",
                "KAGGLE_KEY": "",
            },
        )
        assert result.returncode == 2
        combined = result.stdout + result.stderr
        assert "# auth-check" in result.stdout
        assert "No credentials found" in combined
        assert "You must authenticate before you can call the Kaggle API." not in combined


class TestValidation:
    def test_every_kernel_metadata_is_valid_json(self):
        """Each kernel dir has a complete, parseable kernel-metadata.json
        whose code_file sibling exists on disk."""
        for kernel_dir in (KERNELS_DIR / name for name in ACTIVE_KERNELS):
            meta = kernel_dir / "kernel-metadata.json"
            assert meta.exists(), f"{kernel_dir}: missing kernel-metadata.json"
            data = json.loads(meta.read_text())
            for field in ("id", "title", "code_file", "kernel_type", "language"):
                assert field in data, f"{meta}: missing field {field}"
            nb = kernel_dir / data["code_file"]
            assert nb.exists(), f"{meta}: code_file {nb} does not exist"
            assert data.get("keywords"), f"{meta}: keywords missing"
            assert data.get("is_private") is False, f"{meta}: is_private should be false"

    def test_dataset_metadata_is_valid(self):
        meta = REPO_ROOT / "kaggle" / "shared-datasets" / "eval-results" / "dataset-metadata.json"
        assert meta.exists()
        data = json.loads(meta.read_text())
        for field in ("id", "title", "licenses"):
            assert field in data

    @needs_model_bundle
    def test_model_metadata_is_valid(self):
        meta = REPO_ROOT / "kaggle" / "models" / "duecare_safety_harness" / "model-metadata.json"
        assert meta.exists()
        data = json.loads(meta.read_text())
        for field in ("ownerSlug", "title", "slug", "description"):
            assert field in data
