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

    return None


def _build_prompt(subtask: SubTask, context: dict, tool_result) -> str:
    parts = [f"Task: {subtask.description}"]
    if context:
        parts.append(f"Prior results: {json.dumps(context, indent=2)}")
    if tool_result is not None:
        parts.append(f"Tool ({subtask.tool}) result: {json.dumps(tool_result, indent=2)}")
    return "\n".join(parts)
