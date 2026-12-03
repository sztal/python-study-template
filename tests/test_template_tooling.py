"""Exercise study generation and real local uv/DVC workflows."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import TYPE_CHECKING

import copier
import pytest
import yaml

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT = Path(__file__).resolve().parents[1]
PYTHONS = ("3.13", "3.14", "3.15")


def run(path: Path, *args: str, ok: bool = True) -> subprocess.CompletedProcess[str]:
    """Run an isolated command and retain useful failure diagnostics."""
    result = subprocess.run(  # noqa: S603
        args, cwd=path, text=True, capture_output=True, check=False, timeout=120
    )
    if ok:
        assert result.returncode == 0, result.stdout + result.stderr
    else:
        assert result.returncode != 0, result.stdout + result.stderr
    return result


def uv(path: Path, *args: str, ok: bool = True) -> subprocess.CompletedProcess[str]:
    """Use the generated locked environment."""
    return run(path, "uv", "run", "--locked", *args, ok=ok)


def write(path: Path, content: str) -> None:
    """Create a fixture file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def git_commit(path: Path) -> None:
    """Commit fixture state without executing user or project hooks."""
    run(path, "git", "add", ".")
    run(path, "git", "-c", "core.hooksPath=/dev/null", "commit", "-qm", "Fixture")


@pytest.fixture(scope="session", autouse=True)
def isolated_environment(tmp_path_factory: pytest.TempPathFactory) -> Iterator[None]:
    """Keep tool state and Git identity out of the user's configuration."""
    scratch = tmp_path_factory.mktemp("tool-state")
    with pytest.MonkeyPatch.context() as patch:
        values = {
            "UV_CACHE_DIR": os.environ.get("UV_CACHE_DIR", str(scratch / "uv")),
            "UV_PYTHON_DOWNLOADS": "never",
            "DVC_NO_ANALYTICS": "true",
            "IPYTHONDIR": str(scratch / "ipython"),
            "JUPYTER_RUNTIME_DIR": str(scratch / "jupyter"),
            "DVC_SITE_CACHE_DIR": str(scratch / "dvc-site"),
            "PRE_COMMIT_HOME": str(scratch / "pre-commit"),
            "XDG_CONFIG_HOME": str(scratch / "config"),
            "XDG_CACHE_HOME": str(scratch / "cache"),
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "Test Author",
            "GIT_AUTHOR_EMAIL": "test@example.org",
            "GIT_COMMITTER_NAME": "Test Author",
            "GIT_COMMITTER_EMAIL": "test@example.org",
        }
        for key, value in values.items():
            patch.setenv(key, value)
        patch.delenv("VIRTUAL_ENV", raising=False)
        yield


@pytest.fixture(scope="session")
def source(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Use the current template files even when the checkout has no Git metadata."""
    path = tmp_path_factory.mktemp("source")
    shutil.copy(ROOT / "copier.yaml", path)
    for name in ("template", "extensions", "licenses"):
        shutil.copytree(ROOT / name, path / name)
    return path


def render(source: Path, target: Path, **answers: str) -> Path:
    """Render without executing project initialization."""
    copier.run_copy(
        str(source),
        target,
        defaults=True,
        unsafe=True,
        quiet=True,
        data={"project_name": "Test Study", "user_name": "Test", **answers},
    )
    return target


@pytest.mark.parametrize("version", PYTHONS)
def test_render_python_policy(source: Path, tmp_path: Path, version: str) -> None:
    """Keep headers, interpreter constraints, Ruff and style rules aligned."""
    project = render(source, tmp_path / "study", minimum_python=version)
    config = tomllib.loads((project / "pyproject.toml").read_text())
    assert config["project"]["name"] == "test-study"
    assert config["project"]["version"] == "0.0.0"
    assert config["tool"]["ruff"]["target-version"] == "py" + version.replace(".", "")
    assert (project / ".python-version").read_text().strip() == version
    for module in project.rglob("*.py"):
        assert ("from __future__ import annotations" in module.read_text()) == (
            version == "3.13"
        )
    bans = (
        config["tool"]["ruff"]["lint"]
        .get("flake8-tidy-imports", {})
        .get("banned-api", {})
    )
    assert ("__future__.annotations" in bans) == (version != "3.13")
    assert ("typing.TYPE_CHECKING" in bans) == (version == "3.15")
    assert (
        "lazy import" in (project / "STYLE.md").read_text()
        if version == "3.15"
        else True
    )
    assert config["tool"]["uv"]["default-groups"] == ["workflow", "lint", "notebook"]
    assert "coverage" not in config["tool"]["uv"]["default-groups"]


@pytest.mark.parametrize(
    "license_name",
    [
        "MIT",
        "Apache-2.0",
        "BSD-3-Clause",
        "GPL-3.0-only",
        "LGPL-3.0",
        "MPL-2.0",
        "none",
    ],
)
def test_licenses(source: Path, tmp_path: Path, license_name: str) -> None:
    """License choice renders without package-specific answers."""
    project = render(source, tmp_path / "study", license=license_name)
    assert (project / "LICENSE").is_file() == (license_name != "none")
    tomllib.loads((project / "pyproject.toml").read_text())


@pytest.mark.parametrize(
    "extra",
    [
        "",
        "s3",
        "gs",
        "azure",
        "ssh",
        "gdrive",
        "hdfs",
        "webdav",
        "oss",
        "ssh-gssapi",
        "webhdfs",
        "webhdfs-kerberos",
    ],
)
def test_remote_answers(source: Path, tmp_path: Path, extra: str) -> None:
    """Expose individual backend extras without contacting cloud services."""
    url = f"{extra}://example/study" if extra else "data/remote"
    project = render(
        source, tmp_path / "study", dvc_remote_url=url, dvc_remote_extra=extra
    )
    config = tomllib.loads((project / "pyproject.toml").read_text())
    dependency = f"dvc[{extra}]==3.67.1" if extra else "dvc==3.67.1"
    assert config["dependency-groups"]["workflow"] == [dependency]
    assert config["tool"]["study"]["dvc-remote-url"] == url


def test_scaffold(source: Path, tmp_path: Path) -> None:
    """Keep source-owned scaffold distinct from runtime-owned data and metadata."""
    project = render(source, tmp_path / "study")
    for name in (
        "src/project/paths.py",
        "src/project/params.py",
        "stages/render_notebook.py",
        "scripts/init.py",
        "notebooks/example.py",
        "wiki/data.md",
        "wiki/methods.md",
        ".vscode/settings.json",
    ):
        assert (project / name).is_file()
    for name in (
        ".github/workflows",
        "RELEASING.md",
        "CHANGELOG.md",
        "noxfile.py",
        "docs",
        "zensical.toml",
        "scripts/release.py",
        "data/raw",
        "data/proc",
        "output",
        "uv.lock",
        ".dvc",
        "data/raw.dvc",
    ):
        assert not (project / name).exists()
    assert yaml.safe_load((project / "dvc.yaml").read_text()) == {"stages": {}}
    skills = {
        path.parent.name for path in (project / ".github/skills").glob("*/SKILL.md")
    }
    assert skills == {
        "investigate",
        "fix-bugs",
        "tidy-code",
        "docstring-audit",
        "test-audit",
        "test-coverage-audit",
        "update-readme",
        "create-wiki",
        "update-wiki",
        "agent-context-update",
        "merge-branch",
        "add-stage",
        "pipeline-audit",
        "update-data",
        "render-notebook",
    }
    for path in (project / ".github/skills").glob("*/SKILL.md"):
        assert path.read_text().startswith("---\n")
        frontmatter = yaml.safe_load(path.read_text().split("---", 2)[1])
        assert frontmatter["name"] == path.parent.name
    questions = yaml.safe_load((source / "copier.yaml").read_text())
    assert (
        not {
            "package_layout",
            "package_type",
            "package_manager",
            "cli",
            "nox",
            "github_actions",
            "target_python",
            "pypi_publish",
        }
        & questions.keys()
    )
    hooks = yaml.safe_load((project / ".pre-commit-config.yaml").read_text())
    assert all(repo["repo"] == "local" for repo in hooks["repos"])
    assert all(
        "repro" not in hook["entry"]
        for repo in hooks["repos"]
        for hook in repo["hooks"]
    )


@pytest.fixture(scope="session")
def baseline(source: Path, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Initialize one real study to seed reusable dependency resolution."""
    project = render(source, tmp_path_factory.mktemp("baseline") / "study")
    run(project, "make", "init")
    return project


@pytest.fixture
def project(source: Path, baseline: Path, tmp_path: Path) -> Path:
    """Initialize a fresh repository using the same tested dependency lock."""
    project = render(source, tmp_path / "study")
    shutil.copy(baseline / "uv.lock", project / "uv.lock")
    run(project, "make", "init")
    return project


@pytest.mark.parametrize("version", PYTHONS)
def test_interpreter_and_commands(source: Path, tmp_path: Path, version: str) -> None:
    """Exercise imports, helper tests, hooks and typing on each installed minor."""
    found = subprocess.run(  # noqa: S603
        ["uv", "python", "find", "--no-python-downloads", version],  # noqa: S607
        text=True,
        capture_output=True,
        check=False,
    )
    if found.returncode:
        pytest.skip(f"Python {version} unavailable: {found.stderr}")
    project = render(source, tmp_path / "study", minimum_python=version)
    run(project, "make", "init")
    interpreter = project / ".venv/bin/python"
    for directory in (project, project / "scripts", project / "notebooks"):
        result = run(
            directory,
            str(interpreter),
            "-c",
            "from project.paths import ROOT; from project.params import load_params; "
            "print(ROOT); assert load_params()['seed'] == 42",
        )
        assert str(project) in result.stdout
    run(project, "make", "check")
    run(project, "make", "test")
    run(project, "make", "coverage")
    run(project, "make", "typecheck")
    run(project, "git", "add", ".")
    run(project, "make", "lint")


def test_init_preserves_state_and_recovers_environment(project: Path) -> None:
    """Repeated init preserves hooks, branches, locks, snapshots and user data."""
    run(project, "git", "switch", "-c", "research")
    write(project / "data/raw/user.txt", "user data")
    snapshot = (project / "data/raw.dvc").read_bytes()
    lock = (project / "uv.lock").read_bytes()
    uv(project, "dvc", "remote", "modify", "storage", "url", "data/shared")
    uv(project, "dvc", "remote", "modify", "--local", "storage", "url", "data/machine")
    shared = (project / ".dvc/config").read_bytes()
    local = (project / ".dvc/config.local").read_bytes()
    write(project / ".git/hooks/pre-commit", "#!/bin/sh\nexit 0\n")
    shutil.rmtree(project / ".venv")
    shutil.rmtree(project / "output/figures")
    run(project, "make", "init")
    run(project, "make", "init")
    assert run(project, "git", "branch", "--show-current").stdout.strip() == "research"
    assert (project / "data/raw.dvc").read_bytes() == snapshot
    assert (project / "uv.lock").read_bytes() == lock
    assert (project / ".dvc/config").read_bytes() == shared
    assert (project / ".dvc/config.local").read_bytes() == local
    assert (project / "data/raw/user.txt").read_text() == "user data"
    assert (project / "output/figures").is_dir()
    assert (
        project / ".git/hooks/pre-commit.legacy"
    ).read_text() == "#!/bin/sh\nexit 0\n"


def test_parent_repository_and_worktree(
    source: Path, baseline: Path, tmp_path: Path
) -> None:
    """Reject enclosing repositories and accept an existing root worktree."""
    run(tmp_path, "git", "init", "-q")
    project = render(source, tmp_path / "nested")
    failed = run(project, "make", "init", ok=False)
    assert "enclosing Git repository" in failed.stderr
    assert not (project / "uv.lock").exists()
    run(project, "git", "init", "-q", "--initial-branch", "existing")
    shutil.copy(baseline / "uv.lock", project / "uv.lock")
    run(project, "make", "init")
    assert run(project, "git", "branch", "--show-current").stdout.strip() == "existing"
    git_commit(project)
    worktree = tmp_path / "worktree"
    run(project, "git", "worktree", "add", "-b", "linked", str(worktree))
    snapshot = (worktree / "data/raw.dvc").read_bytes()
    run(worktree, "make", "init")
    assert (worktree / "data/raw.dvc").read_bytes() == snapshot
    assert run(worktree, "git", "branch", "--show-current").stdout.strip() == "linked"


def test_stale_lock_and_partial_dvc(project: Path) -> None:
    """Reject inconsistent state with specific repair instructions, without resets."""
    lock = (project / "uv.lock").read_bytes()
    config = project / "pyproject.toml"
    original = config.read_text()
    config.write_text(original.replace('version = "0.0.0"', 'version = "0.0.1"'))
    failure = run(project, "make", "init", ok=False)
    assert "uv lock" in failure.stderr
    assert (project / "uv.lock").read_bytes() == lock
    config.write_text(original)
    (project / ".dvc/config").unlink()
    failure = run(project, "make", "init", ok=False)
    assert "restore .dvc/config" in failure.stderr
    write(project / ".dvc/config", "")
    run(project, "make", "init")
    uv(project, "dvc", "config", "--unset", "core.remote")
    failure = run(project, "make", "init", ok=False)
    assert "Remotes exist without a default" in failure.stderr
    uv(project, "dvc", "config", "core.remote", "missing")
    failure = run(project, "make", "init", ok=False)
    assert "has no URL" in failure.stderr


def add_pipeline(project: Path) -> None:
    """Build a real two-stage fixture with raw, auxiliary, helper and param inputs."""
    write(project / "data/raw/value.txt", "2")
    write(project / "data/aux/value.txt", "3")
    write(project / "params.yaml", "seed: 42\nprepare:\n  scale: 2\n")
    write(
        project / "stages/prepare.py",
        """from project.paths import RAW, PROC, AUX
from project.params import load_params
value = int((RAW / "value.txt").read_text()) + int((AUX / "value.txt").read_text())
(PROC / "value.txt").write_text(str(value * load_params()["prepare"]["scale"]))
""",
    )
    write(
        project / "stages/report.py",
        """from project.paths import PROC, TABLES
TABLES.mkdir(parents=True, exist_ok=True)
(TABLES / "value.txt").write_text((PROC / "value.txt").read_text())
""",
    )
    common = ["src/project", "pyproject.toml", "uv.lock", ".python-version"]
    pipeline = {
        "stages": {
            "prepare": {
                "cmd": "uv run --locked python stages/prepare.py",
                "deps": [
                    "stages/prepare.py",
                    "data/raw/value.txt",
                    "data/aux/value.txt",
                    *common,
                ],
                "params": ["prepare.scale"],
                "outs": ["data/proc/value.txt"],
            },
            "report": {
                "cmd": "uv run --locked python stages/report.py",
                "deps": ["stages/report.py", "data/proc/value.txt", *common],
                "outs": ["output/tables/value.txt"],
            },
        }
    }
    write(project / "dvc.yaml", yaml.safe_dump(pipeline))
    run(project, "make", "data-add")
    run(project, "make", "repro")


def test_reproduction_and_dependency_invalidation(project: Path) -> None:
    """Cache reruns and invalidate declared data, code, params and environment."""
    add_pipeline(project)
    output = project / "output/tables/value.txt"
    assert output.read_text() == "10"
    timestamp = output.stat().st_mtime_ns
    result = run(project, "make", "repro")
    assert "Running stage" not in result.stdout
    assert output.stat().st_mtime_ns == timestamp
    raw_metadata = (project / "data/raw.dvc").read_bytes()
    write(project / "data/raw/value.txt", "5")
    failed = run(project, "make", "repro", ok=False)
    assert "make data-add" in failed.stderr
    assert (project / "data/raw.dvc").read_bytes() == raw_metadata
    run(project, "make", "data-add")
    run(project, "make", "repro", "STAGE=report")
    assert output.read_text() == "16"
    mutations = {
        "data/aux/value.txt": "7",
        "src/project/__init__.py": '"""Changed helper package."""\n',
        "params.yaml": "seed: 42\nprepare:\n  scale: 3\n",
        "pyproject.toml": (project / "pyproject.toml").read_text()
        + "\n# Environment change\n",
        "uv.lock": (project / "uv.lock").read_text() + "\n# Lock metadata change\n",
        ".python-version": "3.13\n\n",
    }
    for filename, content in mutations.items():
        write(project / filename, content)
        status = json.loads(uv(project, "dvc", "status", "--json").stdout)
        assert "prepare" in status, filename
        run(project, "make", "repro")
    assert output.read_text() == "36"


def test_push_pull_clone_and_clean(project: Path, tmp_path: Path) -> None:
    """A clone keeps raw metadata during init and restores via a local override."""
    add_pipeline(project)
    run(project, "make", "data-push")
    git_commit(project)
    clone = tmp_path / "clone"
    run(tmp_path, "git", "clone", "--quiet", str(project), str(clone))
    snapshot = (clone / "data/raw.dvc").read_bytes()
    run(clone, "make", "init")
    assert (clone / "data/raw.dvc").read_bytes() == snapshot
    uv(clone, "python", "scripts/pipeline.py", "check")
    failure = run(clone, "make", "repro", ok=False)
    assert "make data-pull" in failure.stderr
    uv(
        clone,
        "dvc",
        "remote",
        "modify",
        "--local",
        "storage",
        "url",
        str(project / "data/remote"),
    )
    run(clone, "make", "data-pull")
    assert (clone / "output/tables/value.txt").read_text() == "10"
    assert (clone / "data/raw/value.txt").read_text() == "2"
    assert run(clone, "git", "status", "--porcelain").stdout == ""
    write(clone / ".ruff_cache/example", "cache")
    run(clone, "make", "clean")
    assert not (clone / ".ruff_cache").exists()
    assert (clone / "data/raw/value.txt").exists()
    assert (clone / "output/tables/value.txt").exists()
    assert (clone / ".dvc/cache").exists()


@pytest.mark.parametrize(
    "out",
    [
        "data/raw/changed.csv",
        "data/proc",
        "output",
        "../escaped.csv",
        "/outside-study.csv",
        "s3://bucket/external",
        "stages/leak.csv",
    ],
)
def test_forbidden_outputs(project: Path, out: str) -> None:
    """Reject output ownership violations without needing data or a lockfile."""
    for kind in ("outs", "metrics", "plots"):
        write(
            project / "dvc.yaml",
            yaml.safe_dump({"stages": {"bad": {"cmd": "echo unused", kind: [out]}}}),
        )
        uv(project, "python", "scripts/pipeline.py", "check", ok=False)


def test_expansions_metrics_plots_and_symlinks(project: Path, tmp_path: Path) -> None:
    """Resolve expanded stages, metrics and plots; detect canonical conflicts."""
    write(
        project / "dvc.yaml",
        """stages:
  analysis:
    foreach: [a, b]
    do:
      wdir: stages
      cmd: echo unused
      metrics:
        - ../output/${item}/metric.json
      plots:
        - ../output/${item}/plot.csv
  matrix:
    matrix:
      choice: [c, d]
    cmd: echo unused
    outs:
      - data/proc/${item.choice}/result.csv
""",
    )
    uv(project, "python", "scripts/pipeline.py", "check")
    with (project / "dvc.yaml").open("a") as stream:
        stream.write("  overlap:\n    cmd: echo unused\n    outs: [output/a]\n")
    uv(project, "python", "scripts/pipeline.py", "check", ok=False)
    (project / "output/link").symlink_to(tmp_path, target_is_directory=True)
    write(
        project / "dvc.yaml",
        "stages:\n  escape:\n    cmd: echo unused\n"
        "    outs: [output/link/escape.csv]\n",
    )
    uv(project, "python", "scripts/pipeline.py", "check", ok=False)
    write(
        project / "dvc.yaml",
        "stages:\n  escape:\n    wdir: ..\n    cmd: echo unused\n"
        "    outs: [output/result.csv]\n",
    )
    uv(project, "python", "scripts/pipeline.py", "check", ok=False)


def test_notebook_execution(project: Path) -> None:
    """Execute in the current environment and export only beneath notebook outputs."""
    write(
        project / "notebooks/kernel.py",
        "# %%\nimport sys\nfrom project.paths import ROOT\n"
        "print(sys.executable)\nprint(ROOT)\n",
    )
    uv(
        project,
        "python",
        "stages/render_notebook.py",
        "notebooks/kernel.py",
        "output/notebooks/kernel",
    )
    notebook = json.loads(
        (project / "output/notebooks/kernel/kernel.ipynb").read_text()
    )
    outputs = str(notebook["cells"][0]["outputs"])
    assert str(project / ".venv/bin/python") in outputs
    assert (project / "output/notebooks/kernel/kernel.html").is_file()
    uv(
        project,
        "python",
        "stages/render_notebook.py",
        "notebooks/kernel.py",
        "data/proc/notebook",
        ok=False,
    )


def test_copier_update_preserves_runtime_state(source: Path, tmp_path: Path) -> None:
    """Future template updates merge customized content and leave runtime data alone."""
    template = tmp_path / "template"
    shutil.copytree(source, template)
    run(template, "git", "init", "-q")
    git_commit(template)
    run(template, "git", "tag", "v1.0.0")
    project = render(template, tmp_path / "study")
    run(project, "git", "init", "-q")
    write(
        project / "wiki/methods.md",
        (project / "wiki/methods.md").read_text() + "\nCustom study method.\n",
    )
    runtime = {
        "data/raw.dvc": "outs: []\n",
        ".dvc/config": "[core]\n",
        ".dvc/config.local": "private local setting",
        "data/raw/private.csv": "raw",
        "data/proc/result.csv": "computed",
        "output/figures/result.svg": "figure",
        "uv.lock": "custom lock",
        "dvc.lock": "custom DVC lock",
    }
    for name, content in runtime.items():
        write(project / name, content)
    git_commit(project)
    write(
        template / "template/wiki/methods.md",
        "A new template preface.\n\n"
        + (template / "template/wiki/methods.md").read_text(),
    )
    git_commit(template)
    run(template, "git", "tag", "v1.1.0")
    run(project, sys.executable, "-m", "copier", "update", "--trust", "--defaults")
    text = (project / "wiki/methods.md").read_text()
    assert "Custom study method." in text
    assert "A new template preface." in text
    for name, content in runtime.items():
        assert (project / name).read_text() == content
    assert not list(project.rglob("*.rej"))


def test_remote_bootstrap_becomes_authoritative(project: Path) -> None:
    """Preserve a custom remote name and cloud URL without any data transfer."""
    uv(
        project,
        "dvc",
        "remote",
        "add",
        "--default",
        "shared",
        "https://example.invalid/storage",
    )
    before = (project / ".dvc/config").read_bytes()
    pyproject = project / "pyproject.toml"
    pyproject.write_text(
        pyproject.read_text().replace(
            'dvc-remote-url = "data/remote"', 'dvc-remote-url = "new-bootstrap-default"'
        )
    )
    run(project, "make", "init")
    assert (project / ".dvc/config").read_bytes() == before
    assert not (project / "new-bootstrap-default").exists()


def test_raw_snapshot_cannot_be_a_computation(project: Path) -> None:
    """Reject commands smuggled into the exceptional raw snapshot metadata."""
    raw = project / "data/raw.dvc"
    recorded = raw.read_text()
    raw.write_text("cmd: echo overwrite raw\n" + recorded)
    uv(project, "python", "scripts/pipeline.py", "check", ok=False)


def test_missing_raw_file_requires_restoration(project: Path) -> None:
    """Missing raw content never becomes an automatically accepted new snapshot."""
    write(project / "data/raw/example.txt", "input")
    run(project, "make", "data-add")
    snapshot = (project / "data/raw.dvc").read_bytes()
    shutil.rmtree(project / "data/raw")
    result = run(project, "make", "repro", ok=False)
    assert "make data-pull" in result.stderr
    assert (project / "data/raw.dvc").read_bytes() == snapshot


def test_symlinked_output_root_and_aliases(project: Path, tmp_path: Path) -> None:
    """Reject symlink escapes and canonical overlaps even with distinct spellings."""
    outside = tmp_path / "outside"
    outside.mkdir()
    shutil.rmtree(project / "output")
    (project / "output").symlink_to(outside, target_is_directory=True)
    write(
        project / "dvc.yaml",
        "stages:\n  bad:\n    cmd: echo unused\n    outs: [output/result]\n",
    )
    uv(project, "python", "scripts/pipeline.py", "check", ok=False)
    (project / "output").unlink()
    (project / "output").mkdir()
    (project / "output/alias").symlink_to(
        project / "data/proc", target_is_directory=True
    )
    write(
        project / "dvc.yaml",
        "stages:\n  a:\n    cmd: echo unused\n    outs: [data/proc/result]\n"
        "  b:\n    cmd: echo unused\n    outs: [output/alias/result]\n",
    )
    uv(project, "python", "scripts/pipeline.py", "check", ok=False)


def test_repository_ignores_tool_artifacts(tmp_path: Path) -> None:
    """Retain the template repository's own tool-artifact ignore convention."""
    shutil.copy(ROOT / ".gitignore", tmp_path)
    run(tmp_path, "git", "init", "-q")
    for name in (".tox/py/log", ".testmondata", "build/temp", "dist/package.whl"):
        run(tmp_path, "git", "check-ignore", "--no-index", name)
    run(tmp_path, "git", "check-ignore", "--no-index", "uv.lock", ok=False)
