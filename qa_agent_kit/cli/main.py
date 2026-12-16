import typer

from qa_agent_kit.cli.commands.agents import app as agents_app
from qa_agent_kit.cli.commands.mcp import app as mcp_app
from qa_agent_kit.cli.commands.skills import app as skills_app

app = typer.Typer(
    help="Skills, MCP servers and project instructions for QA engineers.",
    no_args_is_help=True,
    add_completion=False,
)
app.add_typer(skills_app, name="skills")
app.add_typer(mcp_app, name="mcp")
app.add_typer(agents_app, name="agents")
