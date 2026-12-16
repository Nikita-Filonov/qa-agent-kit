from pathlib import Path

from qa_agent_kit.adapters.json import JSONAdapter


class QwenCodeAdapter(JSONAdapter):
    skills_directory = Path(".qwen/skills")
    mcp_path = Path(".qwen/settings.json")
    remote_url_key = "httpUrl"
