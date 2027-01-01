"""Compare the results of the implementations with two versions of a test suite."""

from typing import Annotated

import typer

from jeeves.address import commit_link
from jeeves.comparison import Comparison
from jeeves.comparison_tables import render_comparisons
from jeeves.limits import clean_up_on_termination
from jeeves.project import SPECIFICATIONS
from jeeves.registry import read_repositories
from jeeves.run_reports import MANIFEST, require_file
from jeeves.runners import select_runners
from jeeves.suite_runs import run_versions
from jeeves.versions import checked_out, find_commits


def compare(
    specification: Annotated[str, typer.Option(help="The name of a folder in `specifications`.")],
    before: Annotated[str, typer.Option(help="A commit of the test suite. The command fetches it only if it is not here.")],
    after: Annotated[str, typer.Option(help="Another commit, or a pull request, such as `pull/770/head`.")],
    implementation: Annotated[str | None, typer.Option(help="Test only this implementation.")] = None,
) -> None:
    """Run two versions of a test suite on the same implementations, and print the different results as Markdown.

    A failed test is a result, so only a missing report is an error.
    """
    runners = select_runners(specification, implementation)
    suite = SPECIFICATIONS / specification
    # In an empty folder of a submodule, Git would read the commits of this project.
    require_file(suite / MANIFEST, "Manifest", "--specification")
    clean_up_on_termination()
    commits = find_commits(suite, before, after)
    with checked_out(suite, commits, MANIFEST) as versions:
        comparisons = run_versions(runners, versions)

    typer.echo(_title(specification, commits))
    if comparisons:
        typer.echo(render_comparisons(list(comparisons.values())))
    _require_all(comparisons, [runner.label for runner in runners])


def _require_all(comparisons: dict[str, Comparison], labels: list[str]) -> None:
    missing = ", ".join(label for label in labels if label not in comparisons)
    if missing:
        typer.echo(f"\nNo results: {missing}")
        raise typer.Exit(1)


def _title(specification: str, commits: list[str]) -> str:
    repository = read_repositories().specifications[specification]
    links = " → ".join(commit_link(repository, commit) for commit in commits)
    return f"# {specification}: {links}\n"
