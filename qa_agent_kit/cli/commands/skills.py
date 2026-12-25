from pathlib import Path
from typing import Annotated

import typer

from qa_agent_kit.adapters.factory import get_adapter
from qa_agent_kit.cli.output import command_errors, show_installation
from qa_agent_kit.models.agents import AgentType
from qa_agent_kit.models.languages import DEFAULT_LANGUAGE, Language
from qa_agent_kit.models.skills.names import SkillName, SkillSelection
from qa_agent_kit.services.skills.service import SkillsService

app = typer.Typer(help="List and install agent skills.", no_args_is_help=True)


@app.command("list")
def list_skills() -> None:
    """Show available skill names and languages."""
    with command_errors():
        for skill in SkillsService().catalog.select(SkillSelection.ALL):
            typer.echo(f"{skill.language:8} {skill.name}")


@app.command("install")
def install_skills(
    project: Annotated[Path, typer.Option(help="Existing target project.")] = Path("."),
    agent: Annotated[AgentType, typer.Option(help="Target coding agent.")] = AgentType.CODEX,
    language: Annotated[
        str, typer.Option(help=f"Choose from {', '.join(Language)} or {SkillSelection.ALL}.")
    ] = DEFAULT_LANGUAGE,
    skill: Annotated[
        list[str] | None, typer.Option(help="Install only these names; repeat to select more.")
    ] = None,
    dry_run: Annotated[bool, typer.Option(help="Show changes without writing files.")] = False,
) -> None:
    """Install one skill or a language bundle including base skills."""
    with command_errors():
        installed = SkillsService().install(
            project=project,
            adapter=get_adapter(agent),
            language=SkillSelection.parse(language),
            names=SkillName.parse_many(skill or ()),
            dry_run=dry_run,
        )
        for item in installed:
            show_installation(item.destination, item.status, dry_run)
