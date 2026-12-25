from pathlib import Path

from qa_agent_kit.adapters.json.adapter import JSONAdapter


class ClaudeCodeAdapter(JSONAdapter):
    skills_directory = Path(".claude/skills")
    mcp_path = Path(".mcp.json")
    include_transport = True
