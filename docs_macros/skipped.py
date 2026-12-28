"""Show the tests that an implementation did not run."""

from docs_macros.history import Report


def skipped_change(before: Report | None, after: Report) -> str:
    """Return the number of skipped tests, and its difference from the run before if both runs have one."""
    if after.skipped is None:
        return ''
    if before is None or before.skipped in {None, after.skipped}:
        return str(after.skipped)
    difference = after.skipped - before.skipped
    sign = '+' if difference > 0 else '−'
    return f'{after.skipped} ({sign}{abs(difference)})'


def skipped_difference(suite: str, reports: dict[str, Report]) -> str:
    """Name the number of skipped tests of each implementation; nothing if they are the same."""
    skipped = {name: report.skipped for name, report in reports.items()}
    if len(set(skipped.values()) - {None}) < 2:
        return ''
    numbers = ', '.join(
        f'{name} skips {number}'
        for name, number in skipped.items()
        if number is not None
    )
    return f'The number of skipped {suite} tests differs: {numbers}.'
