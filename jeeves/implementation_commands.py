"""Compare two versions of an implementation, and comment the comparison on a pull request."""

from pathlib import Path
from typing import Annotated

import typer

from jeeves.comparison_file import read_comparison, write_comparison
from jeeves.implementation_runs import compare_versions
from jeeves.implementation_tables import Limit, render
from jeeves.limits import clean_up_on_termination

_Implementation = Annotated[str, typer.Option(help="The name of a folder in `implementations`.")]
# GitHub refuses a comment with more than 65536 characters.
_MOST_ROWS = 100


def compare_implementation(
    implementation: _Implementation,
    before: Annotated[str, typer.Option(help="A commit. The command fetches it only if it is not here.")],
    after: Annotated[str, typer.Option(help="Another commit, or a pull request, such as `pull/421/merge`.")],
    checkout: Annotated[Path | None, typer.Option(help="Another checkout of the implementation.")] = None,
    output: Annotated[Path | None, typer.Option(help="Also write the outcomes to this file, as JSON.")] = None,
) -> None:
    """Run two versions of an implementation on the same test suites, and print the changed results as Markdown.

    A failed test is a result, so only a missing report is an error.
    """
    clean_up_on_termination()
    comparison = compare_versions(implementation, checkout, (before, after))
    if output:
        write_comparison(comparison, output)
    typer.echo(render(comparison))
    if comparison.missing():
        raise typer.Exit(1)


def comparison_comment(
    implementation: _Implementation,
    comparison: Annotated[Path, typer.Option(help="The file that `j compare-implementation --output` wrote.")],
    run: Annotated[str, typer.Option(help="The address of the workflow run that shows the full comparison.")],
) -> None:
    """Print a comparison that an untrusted run wrote as a short comment, after a check of its contents."""
    limit = Limit(_MOST_ROWS, f"[see the full comparison]({run})")
    typer.echo(render(read_comparison(implementation, comparison), limit))
    typer.echo(f"\nThe [workflow run of this pull request]({run}) reported these results.")
