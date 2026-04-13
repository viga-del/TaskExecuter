from agents.planner import plan
from agents.executor import execute
from agents.validator import validate
from memory.short_term import ShortTermMemory
from memory import long_term
from memory import vector_memory
from core.models import TaskPlan, ValidationResult
from config import MAX_ITERATIONS
import uuid
import json
import logging

logger = logging.getLogger(__name__)


class Orchestrator:
    def __init__(self):
        self.memory = ShortTermMemory()
        self.session_id = str(uuid.uuid4())

    def run(self, goal: str) -> dict:
        logger.info(f"[Session {self.session_id}] Goal: {goal}")
        self.memory.add("user", goal)

        # Check both memories for similar past tasks
        past = long_term.search(goal, limit=1)
        similar = vector_memory.search(goal, limit=1)
        if similar:
            self.memory.add("system", f"Semantically similar past task: '{similar[0]['goal']}' (similarity: {similar[0]['similarity']})")
        elif past:
            self.memory.add("system", f"Similar past task: {past[0]['goal']} (score: {past[0]['score']})")

        iteration = 0
        validation = None
        task_plan = None

        while iteration < MAX_ITERATIONS:
            iteration += 1
            task_plan = plan(goal, self.memory)
            context = {}

            for subtask in task_plan.subtasks:
                for dep_id in subtask.depends_on:
                    dep = next((t for t in task_plan.subtasks if t.id == dep_id), None)
                    if dep and dep.result:
                        context[dep_id] = dep.result
                subtask = execute(subtask, context, self.memory)
                context[subtask.id] = subtask.result

            validation = validate(task_plan, self.memory)
            if validation.passed:
                break

            logger.warning(f"Validation failed (score={validation.score}). Retrying.")
            self.memory.add("system", f"Previous attempt failed. Feedback: {validation.feedback}")
            goal = f"{goal}\n\nImprovement needed: {validation.feedback}"

        final_result = self._build_output(task_plan, validation)

        # Save to both memory systems
        long_term.save(self.session_id, task_plan.goal, final_result, validation.score if validation else 0.0)
        vector_memory.save(self.session_id, task_plan.goal, final_result, validation.score if validation else 0.0)

        return final_result

    def stream(self, goal: str):
        """Generator that yields SSE events for streaming UI updates."""
        self.memory.add("user", goal)

        # Check vector memory
        similar = vector_memory.search(goal, limit=1)
        if similar:
            yield self._event("memory", {"message": f"Found similar past task: '{similar[0]['goal']}'"})

        iteration = 0
        validation = None
        task_plan = None

        while iteration < MAX_ITERATIONS:
            iteration += 1
            yield self._event("status", {"message": f"🧠 Planner working (iteration {iteration})..."})

            task_plan = plan(goal, self.memory)
            yield self._event("plan", {"subtasks": [{"id": t.id, "description": t.description, "tool": t.tool} for t in task_plan.subtasks]})

            context = {}
            for subtask in task_plan.subtasks:
                yield self._event("executing", {"id": subtask.id, "description": subtask.description})

                for dep_id in subtask.depends_on:
                    dep = next((t for t in task_plan.subtasks if t.id == dep_id), None)
                    if dep and dep.result:
                        context[dep_id] = dep.result

                subtask = execute(subtask, context, self.memory)
                context[subtask.id] = subtask.result

                yield self._event("subtask_done", {
                    "id": subtask.id,
                    "description": subtask.description,
                    "status": subtask.status.value,
                    "result": str(subtask.result)[:500] if subtask.result else None,
                    "error": subtask.error,
                })

            yield self._event("status", {"message": "🔍 Validator checking results..."})
            validation = validate(task_plan, self.memory)
            yield self._event("validation", validation.model_dump())

            if validation.passed:
                break

            self.memory.add("system", f"Feedback: {validation.feedback}")
            goal = f"{goal}\n\nImprovement needed: {validation.feedback}"

        final_result = self._build_output(task_plan, validation)
        long_term.save(self.session_id, task_plan.goal, final_result, validation.score if validation else 0.0)
        vector_memory.save(self.session_id, task_plan.goal, final_result, validation.score if validation else 0.0)

        yield self._event("done", final_result)

    def _event(self, event: str, data: dict) -> str:
        return f"event: {event}\ndata: {json.dumps(data)}\n\n"

    def _build_output(self, plan: TaskPlan, validation: ValidationResult | None) -> dict:
        return {
            "goal": plan.goal,
            "subtasks": [
                {"id": t.id, "description": t.description, "status": t.status.value, "result": str(t.result) if t.result else None, "error": t.error}
                for t in plan.subtasks
            ],
            "validation": validation.model_dump() if validation else None,
            "session_id": self.session_id,
        }
