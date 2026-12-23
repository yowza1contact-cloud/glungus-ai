import json
import os
from datetime import datetime

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from config import MEMORY_FILE, initialize as initialize_config


console = Console()


def show_message(message, style="cyan", title="GLUNGUS AI"):
    console.print(
        Panel(
            message,
            title=title,
            border_style=style,
            padding=(0, 2)
        )
    )


def initialize():
    initialize_config()

    if not MEMORY_FILE.exists():
        with open(MEMORY_FILE, "w", encoding="utf-8") as file:
            json.dump([], file, indent=4)


def load_memories():
    initialize()

    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError("Memory database must be a list.")

        return data

    except (json.JSONDecodeError, ValueError):
        show_message(
            "The memory database is corrupted.",
            style="red",
            title="ERROR"
        )
        return []


def save_memories(memories):
    initialize()

    temporary_file = MEMORY_FILE.with_name(
        MEMORY_FILE.name + ".tmp"
    )

    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump(
            memories,
            file,
            indent=4,
            ensure_ascii=False
        )

    os.replace(temporary_file, MEMORY_FILE)


def add_memory():
    console.print(
        Panel(
            "Add a new piece of information for Glungus AI to remember.",
            title="ADD MEMORY",
            border_style="cyan"
        )
    )

    content = console.input("[bold cyan]Memory:[/bold cyan] ").strip()

    if not content:
        show_message("Memory cannot be empty.", style="yellow")
        return

    memories = load_memories()

    memory = {
        "id": max(
            (item.get("id", 0) for item in memories),
            default=0
        ) + 1,
        "content": content,
        "created_at": datetime.now().isoformat(
            timespec="seconds"
        )
    }

    memories.append(memory)
    save_memories(memories)

    show_message(
        f"Memory #{memory['id']} saved successfully!",
        style="green",
        title="SUCCESS"
    )


def display_memories(memories):
    if not memories:
        show_message("No memories stored yet.", style="yellow")
        return

    table = Table(
        title="GLUNGUS AI MEMORY",
        border_style="cyan",
        show_lines=True
    )

    table.add_column("ID", style="cyan", justify="right")
    table.add_column("Memory")
    table.add_column("Saved", style="dim")

    for memory in memories:
        table.add_row(
            str(memory.get("id", "?")),
            memory.get("content", ""),
            memory.get("created_at", "Unknown")
        )

    console.print(table)


def list_memories():
    display_memories(load_memories())


def search_memories():
    memories = load_memories()

    query = console.input(
        "\n[bold cyan]Search memories:[/bold cyan] "
    ).strip().lower()

    if not query:
        show_message("Search cannot be empty.", style="yellow")
        return

    results = [
        memory for memory in memories
        if query in memory.get("content", "").lower()
    ]

    if not results:
        show_message("No matching memories found.", style="yellow")
        return

    show_message(
        f"Found {len(results)} result(s).",
        title="SEARCH RESULTS"
    )

    display_memories(results)


def delete_memory():
    memories = load_memories()

    if not memories:
        show_message("There are no memories to delete.", style="yellow")
        return

    display_memories(memories)

    try:
        memory_id = int(
            console.input(
                "\n[bold cyan]Enter memory ID to delete:[/bold cyan] "
            )
        )
    except ValueError:
        show_message("Invalid ID.", style="red")
        return

    updated = [
        memory for memory in memories
        if memory.get("id") != memory_id
    ]

    if len(updated) == len(memories):
        show_message("Memory not found.", style="yellow")
        return

    save_memories(updated)

    show_message(
        f"Memory #{memory_id} deleted.",
        style="green",
        title="SUCCESS"
    )


def clear_memories():
    confirmation = console.input(
        "\n[bold yellow]Delete ALL memories? Type DELETE to confirm:[/bold yellow] "
    )

    if confirmation != "DELETE":
        show_message("Cancelled. No memories were deleted.", style="yellow")
        return

    save_memories([])

    show_message(
        "All memories have been deleted.",
        style="green",
        title="SUCCESS"
    )


def main():
    initialize()

    while True:
        menu = (
            "[cyan]1.[/cyan] Add memory\n"
            "[cyan]2.[/cyan] View memories\n"
            "[cyan]3.[/cyan] Search memories\n"
            "[cyan]4.[/cyan] Delete memory\n"
            "[cyan]5.[/cyan] Clear all memories\n"
            "[cyan]0.[/cyan] Return to main menu"
        )

        console.print(
            Panel(
                menu,
                title="[bold cyan]GLUNGUS AI MEMORY[/bold cyan]",
                border_style="cyan",
                padding=(1, 3)
            )
        )

        choice = console.input(
            "[bold green]Select an option:[/bold green] "
        ).strip()

        if choice == "1":
            add_memory()
        elif choice == "2":
            list_memories()
        elif choice == "3":
            search_memories()
        elif choice == "4":
            delete_memory()
        elif choice == "5":
            clear_memories()
        elif choice == "0":
            show_message("Returning to Glungus AI...")
            break
        else:
            show_message("Invalid option. Try again.", style="yellow")


if __name__ == "__main__":
    main()
