# Multi-Agent AI Task Executor

A smart AI system that works like a team of agents to complete any task you give it.
You type a goal, and the agents plan it, execute it, and check if the result is good.

---

## How It Works

Think of it like a team of 3 workers:

```
You type a goal
      ↓
  🧠 Planner       → breaks your goal into small steps
      ↓
  ⚙️  Executor      → does each step (uses search, calculator, or AI)
      ↓
  ✅ Validator      → checks if the answer is good (score out of 100%)
      ↓
  If not good enough → goes back and tries again
      ↓
  Final Answer
```

---

## The 3 Agents

| Agent | What it does |
|-------|-------------|
| 🧠 Planner | Takes your goal and breaks it into small tasks |
| ⚙️ Executor | Does each small task one by one |
| ✅ Validator | Checks the final answer and gives it a score |

---

## Built-in Tools

The Executor can use these tools to get things done:

| Tool | What it does |
|------|-------------|
| 🔍 Search | Searches the web using DuckDuckGo |
| 🧮 Calculator | Solves math problems safely |
| 🌐 API | Calls any website or online service |

---

## Memory System

The system remembers things so it gets smarter over time:

- **Short-term memory** — remembers what happened during the current task
- **Long-term memory** — saves all past tasks to a database (SQLite)
- **Vector memory** — finds similar past tasks even if you use different words (ChromaDB)

---

## Tech Stack

| Part | Technology |
|------|-----------|
| AI Brain | Groq LLM (free & fast) or OpenAI |
| Backend | Python + FastAPI |
| Gateway | Java Spring Boot |
| Database | SQLite + ChromaDB |
| Web UI | HTML + CSS + JavaScript |
| Container | Docker |

---

## Setup (First Time Only)

**Step 1 — Install Python packages**
```bash
pip install -r requirements.txt
```

**Step 2 — Add your API key**
```bash
copy .env.example .env
```
Then open `.env` and paste your Groq API key (free at https://console.groq.com)
```
GROQ_API_KEY=your_key_here
LLM_PROVIDER=groq
LLM_MODEL=llama-3.3-70b-versatile
```

---

## How to Run

**Start the server**
```bash
python cli.py serve
```

**Open the web UI** — just double-click `ui.html` in your browser

---

## Other Ways to Use It

**Run from terminal**
```bash
python cli.py run "Calculate compound interest on $1000 at 5% for 10 years"
python cli.py run "Explain what is machine learning in simple terms"
python cli.py run "Search latest trends in artificial intelligence"
```

**Browse past tasks**
```bash
python cli.py memory
python cli.py memory --query "compound interest"
```

**Use the REST API**
```bash
# Run a task
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{"goal": "Calculate compound interest for $1000 at 5% for 10 years"}'

# See past tasks
curl http://localhost:8000/memory

# Check if server is running
curl http://localhost:8000/health
```

**Run with Docker (everything in one command)**
```bash
docker-compose up --build
```

---

## Web UI Features

- ▶ **Run Tab** — type your goal and watch agents work in real time
- 🧠 **Memory Tab** — see all past tasks, search by keyword or meaning
- ⚡ **Live Stream** — watch each agent step happen as it runs
- 📊 **Stats** — total tasks, average score, vector memory count

---

## Example Tasks to Try

```
Calculate compound interest on $1000 at 5% for 10 years
What is 15% tip on an $85 restaurant bill
Explain what is machine learning in simple terms
Search latest trends in artificial intelligence
Calculate monthly EMI for a $10000 loan at 8% for 3 years
What is the area of a circle with radius 7
```

---

## Project Structure

```
TaskExecuter/
├── agents/          → Planner, Executor, Validator
├── tools/           → Search, Calculator, API
├── memory/          → Short-term, Long-term, Vector
├── core/            → Orchestrator, LLM client, Models
├── api/             → FastAPI server
├── java-gateway/    → Spring Boot REST gateway
├── cli.py           → Run from terminal
├── ui.html          → Web interface
└── docker-compose.yml
```
