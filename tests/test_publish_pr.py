"""Publishing pull requests: the workflow opens them and never merges, pushes or deploys."""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows" / "publish-pr.yml"

FAKE_GH = """#!/usr/bin/env bash
echo "$@" >> "$FAKE_GH_LOG"
if [ "$1 $2" = "pr list" ] && [ -f "$FAKE_GH_DIR/existing" ]; then echo 5; fi
exit 0
"""


def load():
    doc = yaml.safe_load(WF.read_text(encoding="utf-8"))
    doc["on"] = doc.pop(True, doc.get("on"))
    return doc


def step():
    return load()["jobs"]["open-pull-request"]["steps"][0]


def test_workflow_only_opens_pull_requests_for_publishing_branches():
    doc = load()
    assert doc["on"] == {"push": {"branches": ["publish/*"]}}
    assert doc["permissions"] == {"contents": "read"}
    job = doc["jobs"]["open-pull-request"]
    assert job["permissions"] == {"contents": "read", "pull-requests": "write"}
    assert job["if"] == "${{ github.repository == 'GrokForum/politicianwatch-site' }}"
    raw = WF.read_text(encoding="utf-8")
    for forbidden in ("pr merge", "git push", "--admin", "secrets.", "pull_request_target",
                      "contents: write", "upload-artifact", "deploy-pages", "actions/checkout"):
        assert forbidden not in raw
    for s in job["steps"]:
        assert str(s.get("uses", "")).startswith("actions/") is False or "@" in s["uses"]
    assert step()["env"]["BRANCH"] == "${{ github.ref_name }}"
    assert step()["env"]["REPO"] == "${{ github.repository }}"


def run(tmp_path: Path, branch: str, existing: bool = False):
    bindir = tmp_path / "bin"
    bindir.mkdir()
    (bindir / "gh").write_text(FAKE_GH)
    (bindir / "gh").chmod(0o755)
    state = tmp_path / "state"
    state.mkdir()
    if existing:
        (state / "existing").write_text("")
    env = dict(os.environ, PATH=f"{bindir}:{os.environ['PATH']}", FAKE_GH_DIR=str(state),
               FAKE_GH_LOG=str(tmp_path / "gh.log"), BRANCH=branch, REPO="GrokForum/politicianwatch-site")
    r = subprocess.run(["bash", "-c", step()["run"]], env=env, capture_output=True, text=True)
    log = (tmp_path / "gh.log").read_text() if (tmp_path / "gh.log").exists() else ""
    return r, log


def test_opens_pull_request_for_publishing_branch(tmp_path):
    r, log = run(tmp_path, "publish/12345-1")
    assert r.returncode == 0, r.stderr
    assert "pr create --repo GrokForum/politicianwatch-site --base main --head publish/12345-1" in log


def test_does_not_open_duplicate_pull_request(tmp_path):
    r, log = run(tmp_path, "publish/12345-1", existing=True)
    assert r.returncode == 0, r.stderr
    assert "pr create" not in log


@pytest.mark.parametrize("branch", ["publish/abc-1", "publish/1", "main", "publish/1-1/x", "Publish/1-1", "publish/1-1;id"])
def test_refuses_branches_that_are_not_publishing_branches(tmp_path, branch):
    r, log = run(tmp_path, branch)
    assert r.returncode != 0
    assert log == ""
