from core.llm_client import chat_json
from core.models import SubTask, TaskPlan
from memory.short_term import ShortTermMemory
import uuid

SYSTEM_PROMPT = """You are a Planner agent. Break the user's goal into clear, ordered subtasks.
Each subtask must specify which tool to use if needed: search, calculator, api, system, or null.
Return JSON: {"subtasks": [{"id": "t1", "description": "...", "tool": "search|calculator|api|system|null", "depends_on": []}]}
Keep subtasks minimal and actionable.

Use 'system' tool for ANY laptop/computer action:
- play_on_spotify: when user says "play <song> on spotify" or "play <song> in spotify" — describe as "play <song> on spotify"
- play_song: ONLY when user wants to play a specific song by name on YouTube (e.g. "play shape of you") with NO mention of Spotify
- play_video: ONLY when user wants to play a specific video by name on YouTube
- pause_media: pause or resume currently playing media
- next_track: when user says "next song", "change song", "skip", "next track" in Spotify or any player — describe as "skip to next track"
- prev_track: when user says "previous song", "back", "prev track" — describe as "go to previous track"
- volume_up, volume_down, mute, set_volume
- open_app (notepad, calculator, chrome, spotify, vlc, explorer, etc.)
- open_website, open_file, open_folder
- screenshot, system_info, battery_status
- copy_to_clipboard, get_clipboard
- create_file, read_file, delete_file
- notify, shutdown, restart, sleep, lock, cancel_shutdown
- set_brightness, wifi_status, ip_address
- list_processes, kill_process
- get_time, type_text, run_command"""


def plan(goal: str, memory: ShortTermMemory) -> TaskPlan:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *memory.get_context(),
        {"role": "user", "content": f"Goal: {goal}"},
    ]
    raw = chat_json(messages)
    subtasks = [
        SubTask(id=t.get("id", str(uuid.uuid4())), **{k: v for k, v in t.items() if k != "id"})
        for t in raw["subtasks"]
    ]
    memory.add("assistant", f"Plan created with {len(subtasks)} subtasks.")
    return TaskPlan(goal=goal, subtasks=subtasks)
