from pathlib import Path

from qa_agent_kit.adapters.json.adapter import SettingsJSONAdapter


class GigaCodeAdapter(SettingsJSONAdapter):
    skills_directory = Path(".gigacode/skills")
    mcp_path = Path(".gigacode/settings.json")
