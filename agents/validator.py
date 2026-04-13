from core.llm_client import chat_json
from core.models import TaskPlan, ValidationResult
from memory.short_term import ShortTermMemory

SYSTEM_PROMPT = """You are a Validator agent. Review whether the completed subtasks fully achieve the original goal.
Return JSON: {"passed": true|false, "score": 0.0-1.0, "feedback": "...", "suggestions": ["..."]}
If the final answer is present and correct, score >= 0.85 and set passed=true.
Only fail if the answer is missing, wrong, or completely off-topic."""


def validate(plan: TaskPlan, memory: ShortTermMemory) -> ValidationResult:
    results_summary = "\n".join(
        f"- [{t.id}] {t.description}: {str(t.result)[:200]}" for t in plan.subtasks
    )
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *memory.get_context(),
        {
            "role": "user",
            "content": f"Goal: {plan.goal}\n\nCompleted subtasks:\n{results_summary}",
        },
    ]
    raw = chat_json(messages)
    result = ValidationResult(**raw)
    memory.add("assistant", f"Validation: passed={result.passed}, score={result.score}")
    return result
