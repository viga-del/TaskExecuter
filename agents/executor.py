from core.llm_client import chat, chat_json
from core.models import SubTask, TaskStatus
from memory.short_term import ShortTermMemory
from tools.registry import run_tool
import json

SYSTEM_PROMPT = """You are an Executor agent. Complete the given subtask.
If a tool result is provided, synthesize it into a clear answer.
If no tool is needed, reason through the task and provide the answer directly."""


def execute(subtask: SubTask, context: dict, memory: ShortTermMemory) -> SubTask:
    tool_result = None

    if subtask.tool and subtask.tool != "null":
        try:
            tool_result = _run_tool(subtask, context)
        except Exception as e:
            # tool failed — fall through to LLM reasoning instead
            tool_result = f"Tool error: {e}"

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *memory.get_context(),
        {"role": "user", "content": _build_prompt(subtask, context, tool_result)},
    ]
    result = chat(messages)
    subtask.result = result
    subtask.status = TaskStatus.COMPLETED
    memory.add("assistant", f"Subtask '{subtask.id}' done: {result[:100]}")
    return subtask


def _run_tool(subtask: SubTask, context: dict):
    if subtask.tool == "search":
        return run_tool("search", query=subtask.description)

    if subtask.tool == "calculator":
        # Ask LLM to extract a clean Python-compatible math expression
        raw = chat_json([
            {"role": "system", "content": "Extract the math expression from the task as valid Python. Return JSON: {\"expression\": \"...\"}. Use ** for powers, standard Python operators only. Use actual numbers, no variables."},
            {"role": "user", "content": f"Task: {subtask.description}\nContext: {json.dumps(context)}"},
        ])
        expr = raw.get("expression", "").strip()
        if not expr:
            raise ValueError("Could not extract math expression")
        return run_tool("calculator", expression=expr)

    if subtask.tool == "api":
        parts = subtask.description.split()
        method, url = (parts[0], parts[1]) if len(parts) >= 2 else ("GET", parts[0])
        return run_tool("api", url=url, method=method)

    if subtask.tool == "system":
        raw = chat_json([
            {"role": "system", "content": """You are a system action extractor. Given a task description, return JSON with:
{"action": "<action_name>", "params": {<key>: <value>}}

RULES:
- Use play_on_spotify when user says "play <song> on spotify" or "play <song> in spotify" or "play <song> spotify"
- Use next_track for: "next song", "change song", "skip", "skip track", "next track", "change the song in spotify"
- Use prev_track for: "previous song", "back", "prev track"
- Use pause_media for: "pause", "resume", "pause music"
- Use play_song ONLY when a specific song name is given with NO mention of Spotify
- NEVER use play_song when the user mentions Spotify

Supported actions:
- play_on_spotify: {"query": "song name"}
- play_song: {"query": "song name"}
- play_video: {"query": "video name"}
- pause_media: {}
- next_track: {}
- prev_track: {}
- volume_up: {"steps": 5}
- volume_down: {"steps": 5}
- mute: {}
- set_volume: {"level": 50}
- open_app: {"app": "app name"}
- open_website: {"url": "https://..."}
- open_file: {"path": "C:/..."}
- open_folder: {"path": "C:/..."}
- screenshot: {}
- system_info: {}
- battery_status: {}
- copy_to_clipboard: {"text": "..."}
- get_clipboard: {}
- create_file: {"path": "~/Desktop/file.txt", "content": "..."}
- read_file: {"path": "~/..."}
- delete_file: {"path": "~/..."}
- notify: {"title": "...", "message": "..."}
- shutdown: {"delay": 0}
- restart: {"delay": 0}
- sleep: {}
- lock: {}
- cancel_shutdown: {}
- set_brightness: {"level": 50}
- wifi_status: {}
- ip_address: {}
- list_processes: {}
- kill_process: {"name": "process.exe"}
- get_time: {}
- type_text: {"text": "..."}
- run_command: {"command": "..."}"""},
            {"role": "user", "content": f"Task: {subtask.description}"},
        ])
        action = raw.get("action", "")
        params = raw.get("params", {})
        if not action:
            raise ValueError("Could not determine system action")
        return run_tool("system", action=action, params=params)

    return None


def _build_prompt(subtask: SubTask, context: dict, tool_result) -> str:
    parts = [f"Task: {subtask.description}"]
    if context:
        parts.append(f"Prior results: {json.dumps(context, indent=2)}")
    if tool_result is not None:
        parts.append(f"Tool ({subtask.tool}) result: {json.dumps(tool_result, indent=2)}")
    return "\n".join(parts)
