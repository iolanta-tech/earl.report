"""List the runners of all implementations."""

from types import MappingProxyType

import typer

from jeeves.jsonld_js import RUNNER as JSONLD_JS
from jeeves.lean_yaml_ld import RUNNER as LEAN_YAML_LD
from jeeves.pyld import RUNNER as PYLD
from jeeves.registry import tested_specifications
from jeeves.ruby_json_ld import RUNNER as RUBY_JSON_LD
from jeeves.ruby_yaml_ld import RUNNER as RUBY_YAML_LD
from jeeves.run_reports import require_file
from jeeves.runner import Runner
from jeeves.sophia_rs import RUNNER as SOPHIA_RS

_ALL = (PYLD, JSONLD_JS, RUBY_JSON_LD, RUBY_YAML_LD, SOPHIA_RS, LEAN_YAML_LD)
# By the names of the checkouts.
RUNNERS = MappingProxyType({runner.checkout.name: runner for runner in _ALL})


def select_runners(specification: str, implementation: str | None) -> list[Runner]:
    """Return the runners that test a specification, or only the one of an implementation."""
    names = {implementation} & RUNNERS.keys() if implementation else RUNNERS.keys()
    tested = {name for name in names if specification in tested_specifications(name)}
    runners = [RUNNERS[name] for name in RUNNERS if name in tested]
    if not runners:
        name = implementation or "No implementation"
        raise typer.BadParameter(f"{name} is not tested against {specification}.")
    for runner in runners:
        require_file(runner.checkout / runner.test_runner, f"{runner.label} test runner", "--implementation")
    return runners
