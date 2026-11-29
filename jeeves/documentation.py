"""Build and preview the documentation site."""

import socket

import sh


def build():
    """Build the site with strict checks."""
    sh.mkdocs("build", "--strict", _fg=True)


def serve():
    """Serve the site on a randomly assigned loopback port."""
    host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind((host, 0))
        port = listener.getsockname()[1]

    sh.mkdocs("serve", "--dev-addr", f"{host}:{port}", _fg=True)
