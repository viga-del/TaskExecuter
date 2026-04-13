from core.llm_client import chat_json
from core.models import SubTask, TaskPlan
from memory.short_term import ShortTermMemory
import uuid

SYSTEM_PROMPT = """You are a Planner agent. Break the user's goal into clear, ordered subtasks.
Each subtask must specify which tool to use if needed: search, calculator, api, or null.
Return JSON: {"subtasks": [{"id": "t1", "description": "...", "tool": "search|calculator|api|null", "depends_on": []}]}
Keep subtasks minimal and actionable."""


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
