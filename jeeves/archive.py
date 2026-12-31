"""Copy folders of Git checkouts into an archive."""

import tarfile
from pathlib import Path
from typing import IO

import typer

from jeeves.checkout import files_of


def write_archive(destination: IO[bytes], folders: dict[str, Path]) -> None:
    """Write a tar archive with each folder under its name, without `.git` and the files that Git ignores."""
    with tarfile.open(fileobj=destination, mode="w") as archive_file:
        for name, folder in folders.items():
            _add(archive_file, name, folder)


def _add(archive_file: tarfile.TarFile, name: str, checkout: Path) -> None:
    for relative_path in files_of(checkout):
        path = checkout / relative_path
        if path.parent.resolve() != path.parent:
            raise typer.BadParameter(f"{path} is behind a symbolic link, so it can be outside the checkout.")
        if (path / ".git").exists():  # A submodule, or another repository inside this one.
            _add(archive_file, f"{name}/{relative_path}", path)
        elif path.exists(follow_symlinks=False):  # Git also lists files that somebody deleted without a commit.
            archive_file.add(path, f"{name}/{relative_path}", recursive=False, filter=_without_owner)


def _without_owner(member: tarfile.TarInfo) -> tarfile.TarInfo:
    return member.replace(uid=0, gid=0, uname="", gname="", deep=False)
