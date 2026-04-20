# Multi-Agent AI Task Executor

Type anything you want — the AI will plan it, do it, and check if it worked.
It can answer questions, do math, search the web, and also control your laptop.

---

## How It Works

```
You type a goal
      ↓
  🧠 Planner    → splits your goal into small steps
      ↓
  ⚙️  Executor   → does each step using the right tool
      ↓
  ✅ Validator   → checks if the result is good (scores 0–100%)
      ↓
  If not good → tries again automatically
      ↓
  Final Answer
```

---

## The 3 Agents

| Agent | Job |
|-------|-----|
| 🧠 Planner | Reads your goal and makes a step-by-step plan |
| ⚙️ Executor | Runs each step using tools (search, calculator, system, etc.) |
| ✅ Validator | Scores the final answer and decides if it's good enough |

---

## What It Can Do

### 💬 Answer & Search
- Answer any question using AI
- Search the web (DuckDuckGo)
- Do math calculations
- Call any website or API

### 🎵 Music & Media
- `play kanave kanave song` — opens YouTube and plays it
- `pause music`, `next track`, `previous track`
- `volume up`, `volume down`, `mute`
- `set volume to 50`

### 💻 Open Apps
- `open notepad`, `open calculator`, `open chrome`
- `open spotify`, `open vlc`, `open file explorer`
- `open settings`, `open control panel`

### 🌐 Open Websites
- `open youtube.com`
- `open google.com`
- `search for python tutorials`

### 📁 Files & Folders
- `create a file on desktop called notes.txt`
- `open folder C:/Users`
- `read file ~/Desktop/notes.txt`
- `delete file ~/Desktop/old.txt`

### 🖥️ System Info
- `show system info` — CPU, RAM, disk
- `what is my battery status`
- `what is my IP address`
- `wifi status`
- `what time is it`

### 📸 Screenshot
- `take a screenshot` — saves to your Desktop

### 🔆 Display & Power
- `set brightness to 70`
- `lock the screen`
- `sleep`
- `shutdown` or `restart`
- `cancel shutdown`

### 📋 Clipboard
- `copy hello world to clipboard`
- `get clipboard content`

### 🔔 Notifications
- `send notification saying task is done`

### ⚙️ Processes
- `show running processes`
- `kill process chrome.exe`

---

## Memory

The system remembers past tasks so it gets smarter over time:

- **Short-term** — remembers what happened in the current task
- **Long-term** — saves all past tasks to a local database
- **Smart search** — finds similar past tasks even if you use different words

---

## Setup (First Time Only)

**Step 1 — Install packages**
```bash
pip install -r requirements.txt
```

**Step 2 — Add your API key**
```bash
copy .env.example .env
```
Open `.env` and paste your free Groq API key from https://console.groq.com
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

**Open the web UI** — double-click `ui.html` in your browser

That's it! Type your goal and hit Run.

---

## Other Ways to Use It

**From the terminal**
```bash
python cli.py run "play kanave kanave song"
python cli.py run "take a screenshot"
python cli.py run "open notepad"
python cli.py run "what is my battery status"
python cli.py run "Calculate compound interest on $1000 at 5% for 10 years"
```

**See past tasks**
```bash
python cli.py memory
python cli.py memory --query "compound interest"
```

**With Docker**
```bash
docker-compose up --build
```

---

## Things to Try

```
play kanave kanave song
open notepad
take a screenshot
what is my battery status
volume up
lock the screen
open youtube.com
show system info
what time is it
Calculate compound interest on $1000 at 5% for 10 years
What is 15% tip on an $85 restaurant bill
Search latest trends in artificial intelligence
```

---

## Project Structure

```
TaskExecuter/
├── agents/          → Planner, Executor, Validator
├── tools/           → Search, Calculator, API, System
├── memory/          → Short-term, Long-term, Vector
├── core/            → Orchestrator, LLM client, Models
├── api/             → FastAPI server
├── java-gateway/    → Spring Boot gateway
├── cli.py           → Run from terminal
├── ui.html          → Web interface
└── docker-compose.yml
```
