"""Build and preview the documentation site."""

import sh

# On a telephone keypad, the port spells EARL.
_ADDRESS = "127.0.0.1:3275"


def build() -> None:
    """Build the site with strict checks."""
    sh.mkdocs("build", "--strict", _fg=True)


def serve() -> None:
    """Serve the site at http://127.0.0.1:3275."""
    sh.mkdocs("serve", "--dev-addr", _ADDRESS, _fg=True)
