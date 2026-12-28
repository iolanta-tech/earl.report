"""Render Markdown inside a template."""

from mkdocs.config.defaults import MkDocsConfig
from mkdocs.structure.files import File, Files
from mkdocs.structure.pages import Page


def render_markdown(text: str, page: Page, pages: list[File], config: MkDocsConfig) -> str:
    """Return the HTML of a text, with its links resolved as on the page."""
    # A page takes over its file, so the text gets a file of its own at the same address.
    source = File.generated(config, page.file.src_uri, content=text)
    fragment = Page(None, source, config)
    fragment.markdown = text
    fragment.render(config, Files(pages))
    return fragment.content or ''
