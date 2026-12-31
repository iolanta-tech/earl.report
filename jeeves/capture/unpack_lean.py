"""Unpack a release of Lean without the files that only editors use, because the container has little space.

The archive is the first argument, and the folder is the second one.
"""

import sys
import tarfile

_EDITOR_FILES = (".ilean", ".lean")


def main() -> None:
    """Unpack the archive."""
    with tarfile.open(sys.argv[1]) as release:
        members = (member for member in release if not member.name.endswith(_EDITOR_FILES))
        release.extractall(sys.argv[2], members, filter="data")


if __name__ == "__main__":
    main()
