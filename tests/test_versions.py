"""Test how the commands get two versions of a repository."""

from pathlib import Path

import pytest
import typer

from jeeves.checkout import git
from jeeves.run_reports import MANIFEST
from jeeves.versions import checked_out, find_commits

_IDENTITY = ("-c", "user.name=x", "-c", "user.email=x@example.org", "-c", "commit.gpgsign=false")


def _commit(repository: Path, manifest: str) -> str:
    repository.joinpath("tests", "manifest.jsonld").write_text(manifest)
    git(repository, "add", ".")
    git(repository, *_IDENTITY, "commit", "--message=x")
    return git(repository, "rev-parse", "HEAD")


@pytest.fixture(name="suite")
def _suite(tmp_path: Path) -> Path:
    """Return a clone; its origin has a pull request that the clone does not have."""
    origin = tmp_path / "origin"
    origin.joinpath("tests").mkdir(parents=True)
    git(origin, "init", "--initial-branch=main")
    _commit(origin, "old")
    git(tmp_path, "clone", str(origin), "suite")
    git(origin, "update-ref", "refs/pull/1/head", _commit(origin, "new"))
    git(origin, "reset", "--hard", "HEAD~1")
    return tmp_path.resolve() / "suite"


def test_versions(suite: Path) -> None:
    """Check out both versions at the same time, and leave nothing behind."""
    commits = find_commits(suite, "main", "pull/1/head")
    with checked_out(suite, commits, MANIFEST) as versions:
        texts = [version.joinpath("tests", "manifest.jsonld").read_text() for version in versions]
        names = {version.name for version in versions}
    assert (texts, names) == (["old", "new"], {"suite"})
    assert not any(version.exists() for version in versions)
    assert len(git(suite, "worktree", "list").splitlines()) == 1


@pytest.mark.parametrize("name", ["pull/2/head", ""])
def test_unknown(suite: Path, name: str) -> None:
    """Refuse a commit that does not exist."""
    with pytest.raises(typer.BadParameter):
        find_commits(suite, "main", name)


def test_option(suite: Path, tmp_path: Path) -> None:
    """Never read the name of a commit as an option of Git, which could run a program."""
    marker = tmp_path / "marker"
    with pytest.raises(typer.BadParameter):
        find_commits(suite, "main", f"--upload-pack=touch {marker};")
    assert not marker.exists()


def test_no_manifest(suite: Path) -> None:
    """Refuse a version without a manifest, and remove its checkout."""
    git(suite, "rm", "-r", "tests")
    git(suite, *_IDENTITY, "commit", "--message=x")
    commit = git(suite, "rev-parse", "HEAD")
    with pytest.raises(typer.BadParameter), checked_out(suite, [commit], MANIFEST):
        pytest.fail("The version has no manifest.")
    assert len(git(suite, "worktree", "list").splitlines()) == 1


def test_hook(suite: Path, tmp_path: Path) -> None:
    """Never run a hook that the version brings, even if the configuration selects its folder."""
    marker = tmp_path / "marker"
    hook = suite / "tests" / "post-checkout"
    hook.write_text(f"#!/bin/sh\ntouch {marker}\n")
    hook.chmod(0o755)
    commit = _commit(suite, "hook")
    git(suite, "config", "core.hooksPath", "tests")
    with checked_out(suite, [commit], MANIFEST):
        assert not marker.exists()
