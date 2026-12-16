from pathlib import Path
from typing import Annotated

import typer

from qa_agent_kit.adapters.factory import get_adapter
from qa_agent_kit.adapters.types import AgentType
from qa_agent_kit.cli.output import command_errors, show_installation
from qa_agent_kit.services.mcp.service import MCPService

app = typer.Typer(help="List and configure MCP servers.", no_args_is_help=True)


@app.command("list")
def list_mcp() -> None:
    """Show individual servers and presets."""
    with command_errors():
        catalog = MCPService().catalog
        for server in catalog.servers().values():
            typer.echo(f"server  {server.name:18} {server.description}")
        for preset in catalog.presets().values():
            typer.echo(f"preset  {preset.name:18} {', '.join(preset.servers)}")


@app.command("install")
def install_mcp(
    name: Annotated[str | None, typer.Argument(help="Server name from 'mcp list'.")] = None,
    preset: Annotated[str | None, typer.Option(help="Install a named set of servers.")] = None,
    project: Annotated[Path, typer.Option(help="Existing target project.")] = Path("."),
    agent: Annotated[AgentType, typer.Option(help="Target coding agent.")] = AgentType.CODEX,
    url: Annotated[
        str | None, typer.Option(help="Instance endpoint for a server that requires one.")
    ] = None,
    dry_run: Annotated[bool, typer.Option(help="Show changes without writing files.")] = False,
) -> None:
    """Add a server or preset to the project's MCP configuration."""
    with command_errors():
        result = MCPService().install(
            project=project,
            adapter=get_adapter(agent),
            name=name,
            preset=preset,
            url=url,
            dry_run=dry_run,
        )
        show_installation(result.path, result.status, dry_run)
        typer.echo(f"Servers: {', '.join(result.servers)}")
