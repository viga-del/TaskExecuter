import os
import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.json import JSON
from core.orchestrator import Orchestrator
from memory import long_term

app = typer.Typer(help="Multi-Agent Task Executor")
console = Console()


@app.command()
def run(goal: str = typer.Argument(..., help="The task goal to execute")):
    """Execute a goal using the multi-agent system."""
    console.print(Panel(f"[bold cyan]Goal:[/] {goal}", title="Multi-Agent Executor"))
    orchestrator = Orchestrator()

    with console.status("[bold green]Agents working..."):
        result = orchestrator.run(goal)

    # Display subtasks
    table = Table(title="Subtask Results", show_lines=True)
    table.add_column("ID", style="cyan")
    table.add_column("Description")
    table.add_column("Status", style="green")
    table.add_column("Result")

    for t in result["subtasks"]:
        table.add_row(t["id"], t["description"], t["status"], str(t["result"])[:120])

    console.print(table)

    # Validation
    if result["validation"]:
        v = result["validation"]
        color = "green" if v["passed"] else "red"
        console.print(Panel(
            f"[{color}]Passed: {v['passed']}[/]\nScore: {v['score']}\nFeedback: {v['feedback']}",
            title="Validation"
        ))


@app.command()
def memory(query: str = typer.Option("", help="Search past tasks"), limit: int = 10):
    """Browse long-term memory."""
    records = long_term.search(query, limit) if query else long_term.get_all(limit)
    if not records:
        console.print("[yellow]No memory records found.[/]")
        return
    for r in records:
        console.print(Panel(f"[bold]{r['goal']}[/]\nScore: {r['score']} | {r['created_at']}", title="Memory"))


@app.command()
def serve(
    host: str = typer.Option("127.0.0.1", help="Bind host (internal by default)"),
    port: int = typer.Option(8000, help="Port for the agent engine")
):
    """Start the Python agent engine (internal, called by Java gateway)."""
    import uvicorn
    import threading
    import webbrowser
    import time

    ui_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "ui.html"))

    def open_browser():
        time.sleep(1.5)  # wait for server to start
        webbrowser.open(f"file:///{ui_path}")

    threading.Thread(target=open_browser, daemon=True).start()
    console.print(Panel(f"[bold green]Agent engine running at http://{host}:{port}[/]\n[yellow]Opening UI...[/]"))
    uvicorn.run("api.server:app", host=host, port=port, reload=True)


if __name__ == "__main__":
    app()
