from pathlib import Path

from qa_agent_kit.adapters.json import JSONAdapter


class GigaCodeAdapter(JSONAdapter):
    skills_directory = Path(".gigacode/skills")
    mcp_path = Path(".gigacode/settings.json")
    remote_url_key = "httpUrl"
