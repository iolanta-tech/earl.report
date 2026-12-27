"""MkDocs-Macros helpers for an ADR's status banner.

Copy these helpers into the project's MkDocs macro module. ADR frontmatter may
declare a prerequisite as:

    prerequisite:
      title: Use `example.operation()` for input processing
      url: /project/decisions/use-example-operation/

Then render `{{ adr_metadata(date, status, prerequisite) }}` immediately below
the ADR H1. ADRs without a prerequisite keep using
`{{ adr_metadata(date, status) }}`.
"""

from datetime import date as date_type
from types import MappingProxyType

from mkdocs_macros.plugin import MacrosPlugin

_ADR_STATUS = MappingProxyType({
    'draft': 'Draft',
    'undecided': 'Undecided',
    'decided': 'Decided',
})


_ADR_STATUS_ADMONITION = MappingProxyType({
    'draft': 'note',
    'undecided': 'warning',
    'decided': 'success',
})


def _human_date(date: date_type | str | None) -> str:
    if not date:
        return ''
    parsed = date_type.fromisoformat(date) if isinstance(date, str) else date
    month = parsed.strftime('%B %Y')
    return f'{parsed.day} {month}'


def _adr_metadata_prerequisite(prerequisite: object) -> str:
    if not isinstance(prerequisite, dict):
        return ''
    title = prerequisite.get('title')
    url = prerequisite.get('url')
    if not title or not url:
        return ''
    return f'Depends on [{title}]({url})'


def _title(status: str) -> str:
    return str(status).replace('_', ' ').title()


def adr_metadata(
    date: date_type | str | None,
    status: str,
    prerequisite: dict[str, str] | None = None,
) -> str:
    """Return the status banner of an ADR."""
    key = str(status).lower()
    parts = [_ADR_STATUS.get(key, _title(status))]
    if date:
        parts.append(f':material-calendar-clock: {_human_date(date)}')
    prerequisite_part = _adr_metadata_prerequisite(prerequisite)
    if prerequisite_part:
        parts.append(prerequisite_part)
    admonition = _ADR_STATUS_ADMONITION.get(key, 'note')
    title = ' · '.join(parts)
    return f'!!! {admonition} "{title}"\n'


def define_env(env: MacrosPlugin) -> None:
    """Register the macro with mkdocs-macros-plugin."""
    env.macro(adr_metadata)
