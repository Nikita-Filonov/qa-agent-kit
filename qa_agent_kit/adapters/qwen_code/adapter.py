from pathlib import Path

from qa_agent_kit.adapters.json.adapter import SettingsJSONAdapter


class QwenCodeAdapter(SettingsJSONAdapter):
    skills_directory = Path(".qwen/skills")
    mcp_path = Path(".qwen/settings.json")
