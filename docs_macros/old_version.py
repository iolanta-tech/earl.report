"""Find the tests that are about JSON-LD 1.0."""

from collections import defaultdict
from pathlib import PurePosixPath

QUERY = 'docs/queries/old-version-tests.rq'
_GRAPH_PREFIX = 'sparqld:'

# The addresses of the tests by the specification and the commit of its suite, such as `json-ld-api/fd4f7eb…`.
type OldVersionTests = dict[str, set[str]]


def read_old_version_tests(rows: list[dict[str, str]]) -> OldVersionTests:
    """Return the JSON-LD 1.0 tests of each test suite commit, also of a commit without such tests."""
    tests = defaultdict(set)
    for row in rows:
        path = PurePosixPath(row['suite'].removeprefix(_GRAPH_PREFIX))
        suite_tests = tests[str(path.with_suffix(''))]
        if row.get('test'):
            suite_tests.add(row['test'])
    return dict(tests)


def report_old_tests(path: PurePosixPath, tests: OldVersionTests) -> set[str]:
    """Return the JSON-LD 1.0 tests of the suite that a report names in its path."""
    suite = f'{path.parts[1]}/{path.stem}'
    if suite not in tests:
        raise ValueError(f'docs/{suite}.yamlld is missing. `j record` writes it.')
    return tests[suite]
