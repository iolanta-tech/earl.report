"""Link to the pages of the tested repositories."""

OWN_REPOSITORY = 'https://github.com/iolanta-tech/earl.report'


def page_link(folder: str, label: str) -> str:
    """Return a link to the page of an implementation, of a specification or of both."""
    return f'[{label}](/{folder}/index.md)'
