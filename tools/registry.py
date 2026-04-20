from tools.search import search
from tools.calculator import calculate
from tools.api_tool import call_api
from tools.system_tool import run_system_action

TOOL_REGISTRY: dict = {
    "search": search,
    "calculator": calculate,
    "api": call_api,
    "system": run_system_action,
}


def run_tool(name: str, **kwargs):
    if name not in TOOL_REGISTRY:
        raise ValueError(f"Unknown tool: '{name}'. Available: {list(TOOL_REGISTRY)}")
    return TOOL_REGISTRY[name](**kwargs)
