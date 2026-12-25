from pathlib import Path
from typing import Annotated

import typer

from qa_agent_kit import config
from qa_agent_kit.adapters.factory import get_adapter
from qa_agent_kit.cli.arguments import parse_server_name
from qa_agent_kit.cli.output import command_errors, show_installation
from qa_agent_kit.models.agents import AgentType
from qa_agent_kit.services.mcp.service import MCPService

app = typer.Typer(help="List and configure MCP servers.", no_args_is_help=True)


@app.command("list")
def list_mcp() -> None:
    """Show available servers."""
    with command_errors():
        for server in MCPService(config.CONTENT_ROOT).list_servers():
            typer.echo(f"{server.name:18} {server.description}")


@app.command("install")
def install_mcp(
    name: Annotated[str, typer.Argument(help="Server name from 'mcp list'.")],
    project: Annotated[Path, typer.Option(help="Existing target project.")] = Path("."),
    agent: Annotated[AgentType, typer.Option(help="Target coding agent.")] = AgentType.CODEX,
    url: Annotated[
        str | None, typer.Option(help="Instance endpoint for a server that requires one.")
    ] = None,
    dry_run: Annotated[bool, typer.Option(help="Show changes without writing files.")] = False,
) -> None:
    """Add a server to the project's MCP configuration."""
    with command_errors():
        result = MCPService(config.CONTENT_ROOT).install(
            project=project,
            adapter=get_adapter(agent),
            name=parse_server_name(name),
            url=url,
            dry_run=dry_run,
        )
        show_installation(result.path, result.status, dry_run)
        typer.echo(f"Server: {result.server}")
