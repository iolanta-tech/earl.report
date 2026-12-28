# Install the packages of the lock file, with the given options of `uv sync`, and show the version of Python.
install_packages() {
    export UV_PYTHON=/usr/local/bin/python
    uv sync --quiet --locked "$@" >&2
    uv run --no-sync python -c 'import platform; print(platform.python_implementation(), platform.python_version())'
}
