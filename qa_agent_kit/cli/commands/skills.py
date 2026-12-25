from pathlib import Path
from typing import Annotated

import typer

from qa_agent_kit import config
from qa_agent_kit.adapters.factory import get_adapter
from qa_agent_kit.cli.arguments import parse_language, parse_skill_names
from qa_agent_kit.cli.output import command_errors, show_installation
from qa_agent_kit.models.agents import AgentType
from qa_agent_kit.models.languages import DEFAULT_LANGUAGE, Language
from qa_agent_kit.services.skills.service import SkillsService

ALL_GROUPS = "all"

app = typer.Typer(help="List and install agent skills.", no_args_is_help=True)


@app.command("list")
def list_skills() -> None:
    """Show available skill names and languages."""
    with command_errors():
        for skill in SkillsService(config.CONTENT_ROOT).list_skills():
            typer.echo(f"{skill.language:8} {skill.name}")


@app.command("install")
def install_skills(
    project: Annotated[Path, typer.Option(help="Existing target project.")] = Path("."),
    agent: Annotated[AgentType, typer.Option(help="Target coding agent.")] = AgentType.CODEX,
    language: Annotated[
        str, typer.Option(help=f"Choose from {', '.join(Language)} or {ALL_GROUPS}.")
    ] = DEFAULT_LANGUAGE,
    skill: Annotated[
        list[str] | None, typer.Option(help="Install only these names; repeat to select more.")
    ] = None,
    dry_run: Annotated[bool, typer.Option(help="Show changes without writing files.")] = False,
) -> None:
    """Install one skill or a language bundle including base skills."""
    with command_errors():
        groups = tuple(Language) if language == ALL_GROUPS else parse_language(language).groups
        installed = SkillsService(config.CONTENT_ROOT).install(
            project=project,
            skills_directory=get_adapter(agent).skills_directory,
            groups=groups,
            names=parse_skill_names(skill or ()),
            dry_run=dry_run,
        )
        for item in installed:
            show_installation(item.destination, item.status, dry_run)
