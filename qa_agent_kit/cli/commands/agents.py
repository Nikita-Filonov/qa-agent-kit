from pathlib import Path
from typing import Annotated

import typer

from qa_agent_kit import config
from qa_agent_kit.cli.arguments import parse_language
from qa_agent_kit.cli.output import command_errors, show_installation
from qa_agent_kit.models.languages import DEFAULT_LANGUAGE, Language
from qa_agent_kit.services.agents.service import AgentsService

app = typer.Typer(help="Create project instructions by language.", no_args_is_help=True)


@app.command("list")
def list_languages() -> None:
    """Show available instruction languages."""
    with command_errors():
        for instructions in AgentsService(config.CONTENT_ROOT).list_languages():
            typer.echo(instructions.language)


@app.command("init")
def init_agents(
    language: Annotated[
        str, typer.Option(help=f"Include base rules. Choices: {', '.join(Language)}.")
    ] = DEFAULT_LANGUAGE,
    project: Annotated[Path, typer.Option(help="Existing target project.")] = Path("."),
    dry_run: Annotated[bool, typer.Option(help="Show changes without writing files.")] = False,
) -> None:
    """Create AGENTS.md from base rules and the selected language."""
    with command_errors():
        result = AgentsService(config.CONTENT_ROOT).init(
            project=project, language=parse_language(language), dry_run=dry_run
        )
        show_installation(result.path, result.status, dry_run)

        if not dry_run:
            typer.echo("Adapt the commands and paths in AGENTS.md to your project.")
