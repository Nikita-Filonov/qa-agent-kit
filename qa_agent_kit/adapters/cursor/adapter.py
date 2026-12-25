from pathlib import Path

from qa_agent_kit.adapters.json.adapter import JSONAdapter


class CursorAdapter(JSONAdapter):
    skills_directory = Path(".cursor/skills")
    mcp_path = Path(".cursor/mcp.json")
    environment_prefix = "env:"
