from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from core.orchestrator import Orchestrator
from memory import long_term, vector_memory

app = FastAPI(title="Multi-Agent Task Executor", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class TaskRequest(BaseModel):
    goal: str


@app.post("/run")
async def run_task(request: TaskRequest):
    if not request.goal.strip():
        raise HTTPException(status_code=400, detail="Goal cannot be empty.")
    orchestrator = Orchestrator()
    return orchestrator.run(request.goal)


@app.post("/stream")
async def stream_task(request: TaskRequest):
    if not request.goal.strip():
        raise HTTPException(status_code=400, detail="Goal cannot be empty.")
    orchestrator = Orchestrator()
    return StreamingResponse(
        orchestrator.stream(request.goal),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/memory")
async def get_memory(query: str = "", limit: int = 10):
    if query:
        return long_term.search(query, limit=limit)
    return long_term.get_all(limit=limit)


@app.get("/memory/semantic")
async def semantic_search(query: str, limit: int = 5):
    if not query:
        raise HTTPException(status_code=400, detail="Query required.")
    return vector_memory.search(query, limit=limit)


@app.get("/memory/stats")
async def memory_stats():
    all_records = long_term.get_all(limit=1000)
    avg_score = sum(r["score"] for r in all_records) / len(all_records) if all_records else 0
    return {
        "total_tasks": len(all_records),
        "vector_count": vector_memory.count(),
        "avg_score": round(avg_score, 2),
    }


@app.get("/health")
async def health():
    return {"status": "ok", "version": "2.0.0"}
