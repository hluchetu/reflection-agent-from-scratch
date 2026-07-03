from __future__ import annotations

import argparse
from pathlib import Path

from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.styles import Style
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.text import Text

from sophons.agents.hooks import AfterModelCall

from .main import run_reflection

console = Console()

_PROMPT_STYLE = Style.from_dict({"prompt": "bold #5f87ff"})
_HISTORY_FILE = Path.home() / ".reflection_agent_history"


def _print_header(thinking: bool) -> None:
    suffix = "  [dim cyan]--thinking[/dim cyan]" if thinking else ""
    console.print()
    console.print(
        Panel.fit(
            f"[bold white]Reflection Agent[/bold white]  [dim]generator: deepseek-reasoner · critic: deepseek-chat[/dim]{suffix}\n"
            "[dim]Type your question and press Enter. [bold]exit[/bold] or Ctrl+C to quit.[/dim]",
            border_style="bright_black",
            padding=(0, 2),
        )
    )
    console.print()


def _print_user(text: str) -> None:
    console.print(Panel(
        Text(text, style="white"),
        title="[bold #5f87ff]You[/bold #5f87ff]",
        border_style="#5f87ff",
        padding=(0, 1),
    ))


def _print_draft(draft: str, iteration: int) -> None:
    label = "Draft" if iteration == 0 else f"Revision {iteration}"
    console.print(Panel(
        Markdown(draft),
        title=f"[bold #2dba4e]{label}[/bold #2dba4e]",
        border_style="#2dba4e",
        padding=(0, 1),
    ))


def _print_critique(feedback: str, iteration: int) -> None:
    satisfied = feedback.strip().upper().startswith("SATISFIED")
    title = "[bold green]Critic — Satisfied[/bold green]" if satisfied else f"[bold yellow]Critic — Round {iteration + 1}[/bold yellow]"
    border = "green" if satisfied else "#facc15"
    console.print(Panel(
        feedback,
        title=title,
        border_style=border,
        padding=(0, 1),
    ))


def _print_response(text: str, iterations: int) -> None:
    console.print(Panel(
        Markdown(text),
        title="[bold #2dba4e]Agent[/bold #2dba4e]",
        subtitle=f"[dim]iterations={iterations}[/dim]",
        border_style="#2dba4e",
        padding=(0, 1),
    ))


def _on_after_model(event: AfterModelCall) -> None:
    reasoning = event.message.metadata.get("reasoning")
    if reasoning:
        console.print(Panel(
            reasoning,
            title="[bold magenta]Thinking[/bold magenta]",
            border_style="magenta",
            padding=(0, 1),
        ))


def main() -> None:
    parser = argparse.ArgumentParser(prog="reflection-chat", description="Reflection agent CLI")
    parser.add_argument("--thinking", action="store_true", help="Show model reasoning")
    args = parser.parse_args()

    _print_header(args.thinking)

    session: PromptSession = PromptSession(
        history=FileHistory(str(_HISTORY_FILE)),
        style=_PROMPT_STYLE,
    )

    while True:
        try:
            user_input = session.prompt("  You › ", style=_PROMPT_STYLE).strip()
        except KeyboardInterrupt:
            console.print("\n[dim]Interrupted.[/dim]")
            break
        except EOFError:
            break

        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit", "/exit", "/quit"}:
            console.print("[dim]Goodbye.[/dim]")
            break

        console.print()
        _print_user(user_input)
        console.print()

        try:
            with console.status("[dim]Generating draft...[/dim]", spinner="dots") as status:
                def on_draft(draft: str, iteration: int) -> None:
                    _print_draft(draft, iteration)
                    status.update("[dim]Critiquing...[/dim]")

                def on_critique(feedback: str, iteration: int) -> None:
                    _print_critique(feedback, iteration)
                    if not feedback.strip().upper().startswith("SATISFIED"):
                        status.update("[dim]Revising...[/dim]")

                state = run_reflection(
                    objective=user_input,
                    on_draft=on_draft,
                    on_critique=on_critique,
                    on_after_model=_on_after_model if args.thinking else None,
                )

            console.print()
            _print_response(state.response, len(state.critiques) + 1)
            console.print()

        except KeyboardInterrupt:
            console.print("\n[dim]Cancelled.[/dim]\n")
        except Exception as exc:
            console.print(f"\n[bold red]Error:[/bold red] {exc}\n")
