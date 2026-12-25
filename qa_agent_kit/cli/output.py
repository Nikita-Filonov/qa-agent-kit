from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import typer

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.files import WriteStatus


@contextmanager
def command_errors() -> Iterator[None]:
    try:
        yield
    except (KitError, OSError, UnicodeError) as error:
        typer.secho(f"Error: {error}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from error


def show_installation(path: Path, status: WriteStatus, dry_run: bool) -> None:
    prefix = "dry-run: " if dry_run else ""
    typer.echo(f"{prefix}{status.value:9} {path}")
