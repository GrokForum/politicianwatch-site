"""Pull-request check: fresh checkout, read-only, no deployment."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
PR = ROOT / ".github" / "workflows" / "pr-check.yml"
CLEAN = "Check that local-only files are absent"
CONCURRENCY = "pr-check-" + "$" + "{{ github.event.pull_request.number || github.ref }}"


def load(path=PR):
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    doc["on"] = doc.pop(True, doc.get("on"))
    return doc


def job():
    jobs = load()["jobs"]
    assert list(jobs) == ["build-and-test"]
    return jobs["build-and-test"]


def step(name):
    matches = [s for s in job()["steps"] if s.get("name") == name]
    assert len(matches) == 1, name
    return matches[0]


def run(root, name=CLEAN, **extra):
    env = dict(os.environ, GITHUB_OUTPUT=str(root / "github-output"), **extra)
    env["PATH"] = os.pathsep.join(([extra["PATH"].split(os.pathsep)[0]] if "PATH" in extra else []) + [str(Path(sys.executable).parent), env["PATH"]])
    return subprocess.run(
        ["bash", "--noprofile", "--norc", "-e", "-o", "pipefail", "-c", step(name)["run"]],
        cwd=root, env=env, text=True, capture_output=True,
    )


def init(root):
    root.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    return root


def test_triggers_timeout_and_per_pull_request_concurrency():
    doc = load()
    assert doc["on"] == {"pull_request": {"branches": ["main"]}, "push": {"branches": ["publish/*"]}, "workflow_dispatch": None}
    assert job()["name"] == "pr-check / build-and-test"
    assert job()["runs-on"] == "ubuntu-latest"
    assert job()["timeout-minutes"] == 20
    assert doc["concurrency"] == {"group": CONCURRENCY, "cancel-in-progress": True}
    assert doc["defaults"] == {"run": {"shell": "bash"}}


def test_read_only_fresh_checkout_and_no_deployment_or_artifacts():
    doc = load()
    j = job()
    assert doc["permissions"] == {"contents": "read"}
    assert j["permissions"] == {"contents": "read"}
    for scope in (doc, j, *j["steps"]):
        for key in ("environment", "if", "continue-on-error", "uses-workflow"):
            assert key not in scope
    assert "uses" not in j
    steps = j["steps"]
    assert [s["uses"] for s in steps if "uses" in s] == [
        "actions/checkout@11d5960a326750d5838078e36cf38b85af677262",
        "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065",
    ]
    assert steps[0]["uses"].startswith("actions/checkout@")
    assert steps[0]["with"] == {"clean": True, "fetch-depth": 0, "persist-credentials": False}
    assert steps[1]["with"] == {"python-version": "3.13"}
    assert steps[2]["name"] == CLEAN
    raw = PR.read_text(encoding="utf-8")
    for forbidden in ("secrets.", "upload-artifact", "upload-pages-artifact", "deploy-pages",
                      "git push", "id-token", "pull_request_target", "rsync"):
        assert forbidden not in raw


def test_code_owner_for_github_directory():
    assert (ROOT / ".github" / "CODEOWNERS").read_text(encoding="utf-8") == "/.github/ @GrokForum\n"


def test_clean_checkout_is_accepted(tmp_path):
    root = init(tmp_path / "repo")
    (root / "README.md").write_text("synthetic", encoding="utf-8")
    (root / ".git" / "ignored.local.txt").write_text("synthetic", encoding="utf-8")
    (root / "data" / "raw").mkdir(parents=True)
    (root / "data" / "raw" / "manifest.jsonl").write_text("", encoding="utf-8")
    (root / "data" / "raw" / "file.pdf.sha256").write_text("synthetic", encoding="utf-8")
    result = run(root)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "No local-only files found." in result.stdout


@pytest.mark.parametrize("name", [
    ".env",
    ".env.production",
    "production.env",
    "ENV.production",
    "nested/env.production",
    ".envrc",
    "nested/.ENVRC",
    ".envrc.local",
    "nested/.ENV",
    "drafts-local/note.md",
    "nested/drafts-local/note.md",
    "private-evidence.txt",
    "private-evidence/item.txt",
    "nested/private_evidence/item.txt",
    "tests/names.local.txt",
    ".popia-names.local",
    "nested/NAMES.LOCAL.JSON",
    "secrets/token.txt",
    "key.pem",
    "key.key",
    "private/item.txt",
])
def test_local_only_files_are_rejected(tmp_path, name):
    root = init(tmp_path / "repo")
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("synthetic", encoding="utf-8")
    result = run(root)
    assert result.returncode != 0
    assert "Unexpected local-only files" in result.stdout


def test_tracked_file_removed_from_working_tree_is_rejected(tmp_path):
    root = init(tmp_path / "repo")
    path = root / "tracked.env"
    path.write_text("synthetic", encoding="utf-8")
    subprocess.run(["git", "add", "-f", "tracked.env"], cwd=root, check=True)
    path.unlink()
    result = run(root)
    assert result.returncode != 0
    assert "tracked.env" in result.stdout


def test_broken_symbolic_link_is_rejected(tmp_path):
    root = init(tmp_path / "repo")
    (root / "link.local.txt").symlink_to(root / "missing")
    result = run(root)
    assert result.returncode != 0
    assert "link.local.txt" in result.stdout


def test_guard_fails_when_git_index_cannot_be_read(tmp_path):
    root = tmp_path / "not-a-repo"
    root.mkdir()
    result = run(root, GIT_CEILING_DIRECTORIES=str(tmp_path))
    assert result.returncode != 0


def test_install_and_tests_are_pinned():
    install = step("Install pinned test packages")["run"]
    for package in ("pytest==9.2.0", "pyyaml==6.0.3", "iniconfig==2.3.1",
                    "pluggy==1.7.0", "packaging==26.3", "pygments==2.21.0"):
        assert package in install.split()
    assert step("Tests")["run"] == "python -m pytest -q tests"
    assert job()["steps"][-1]["name"] == "Check published files and indexing"


def synthetic_site(root):
    page = ('<!doctype html><html><head><meta name="robots" content="noindex, nofollow"></head>'
            '<body><div class="draft" role="note"><p><strong>DRAFT.</strong></p></div></body></html>')
    (root / "index.html").write_text(page, encoding="utf-8")
    (root / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    shutil.copy(ROOT / "_config.yml", root / "_config.yml")
    write_manifest(root)


def write_manifest(root, extra=()):
    names = ["index.html", "robots.txt", "_config.yml", *extra]
    manifest = {
        "status": "draft",
        "indexable": False,
        "files": {n: hashlib.sha256((root / n).read_bytes()).hexdigest() for n in names},
    }
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


def test_current_site_passes_file_and_indexing_checks():
    result = run(ROOT, "Check published files and indexing")
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("mutation", [
    None, "noindex", "draft", "robots", "checksum", "changes", ".github",
    "manifest-changes", "indexable", "empty",
])
def test_site_file_and_indexing_checks_fail_closed(tmp_path, mutation):
    root = tmp_path
    synthetic_site(root)
    index = root / "index.html"
    if mutation == "noindex":
        index.write_text(index.read_text().replace("noindex, nofollow", "index, follow"))
        write_manifest(root)
    elif mutation == "draft":
        index.write_text(index.read_text().replace("<strong>DRAFT.</strong>", ""))
        write_manifest(root)
    elif mutation == "robots":
        (root / "robots.txt").write_text("User-agent: *\nAllow: /\n")
        write_manifest(root)
    elif mutation == "checksum":
        index.write_text(index.read_text() + "changed")
    elif mutation in ("changes", ".github"):
        cfg = root / "_config.yml"
        cfg.write_text(cfg.read_text().replace("  - " + mutation + "/\n", ""))
        write_manifest(root)
    elif mutation == "manifest-changes":
        (root / "changes").mkdir()
        (root / "changes" / "record.md").write_text("synthetic")
        write_manifest(root, ["changes/record.md"])
    elif mutation in ("indexable", "empty"):
        p = root / "manifest.json"
        m = json.loads(p.read_text())
        if mutation == "indexable":
            m["indexable"] = True
        else:
            m["files"] = {}
        p.write_text(json.dumps(m))
    result = run(root, "Check published files and indexing")
    assert (result.returncode == 0) == (mutation is None), result.stdout + result.stderr
