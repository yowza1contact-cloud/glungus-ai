import json
import os
from datetime import datetime

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from config import (
    CONVERSATION_FILE,
    initialize as initialize_config
)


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

    if not CONVERSATION_FILE.exists():
        with open(CONVERSATION_FILE, "w", encoding="utf-8") as file:
            json.dump([], file, indent=4)


def load_conversations():
    initialize()

    try:
        with open(CONVERSATION_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError("Invalid conversation database.")

        return data

    except (json.JSONDecodeError, ValueError):
        show_message(
            "The conversation database is corrupted.",
            style="red",
            title="ERROR"
        )
        return []


def save_conversations(conversations):
    initialize()

    temporary_file = CONVERSATION_FILE.with_name(
        CONVERSATION_FILE.name + ".tmp"
    )

    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump(
            conversations,
            file,
            indent=4,
            ensure_ascii=False
        )

    os.replace(temporary_file, CONVERSATION_FILE)


def create_conversation():
    conversations = load_conversations()

    title = console.input(
        "\n[bold cyan]Conversation title:[/bold cyan] "
    ).strip()

    if not title:
        show_message("Title cannot be empty.", style="yellow")
        return

    next_id = max(
        (c.get("id", 0) for c in conversations),
        default=0
    ) + 1

    now = datetime.now().isoformat(timespec="seconds")

    conversation = {
        "id": next_id,
        "title": title,
        "created_at": now,
        "updated_at": now,
        "messages": []
    }

    conversations.append(conversation)
    save_conversations(conversations)

    show_message(
        f"Conversation #{next_id} created!",
        style="green",
        title="SUCCESS"
    )

    add_messages(next_id)


def add_messages(conversation_id):
    conversations = load_conversations()

    conversation = next(
        (
            c for c in conversations
            if c["id"] == conversation_id
        ),
        None
    )

    if conversation is None:
        show_message("Conversation not found.", style="red")
        return

    console.print(
        Panel(
            "Enter messages below.\n"
            "Use [bold cyan]/done[/bold cyan] to finish.",
            title="ADD MESSAGES",
            border_style="cyan"
        )
    )

    while True:
        role = console.input(
            "[bold cyan]Who is speaking? (You/Glungus):[/bold cyan] "
        ).strip()

        if role.lower() == "/done":
            break

        if role.lower() not in ("you", "glungus"):
            show_message(
                "Enter You, Glungus, or /done.",
                style="yellow"
            )
            continue

        content = console.input(
            "[bold cyan]Message:[/bold cyan] "
        ).strip()

        if not content:
            show_message("Message cannot be empty.", style="yellow")
            continue

        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(
                timespec="seconds"
            )
        }

        conversation["messages"].append(message)
        conversation["updated_at"] = message["timestamp"]

        save_conversations(conversations)

        show_message("Message saved!", style="green", title="SUCCESS")


def display_conversations(conversations):
    if not conversations:
        show_message("No conversations found.", style="yellow")
        return

    table = Table(
        title="CONVERSATION HISTORY",
        border_style="cyan",
        show_lines=True
    )

    table.add_column("ID", style="cyan", justify="right")
    table.add_column("Title")
    table.add_column("Messages", justify="right")
    table.add_column("Created", style="dim")

    for conversation in conversations:
        table.add_row(
            str(conversation.get("id", "?")),
            conversation.get("title", "Untitled"),
            str(len(conversation.get("messages", []))),
            conversation.get("created_at", "Unknown")
        )

    console.print(table)


def list_conversations():
    display_conversations(load_conversations())


def view_conversation():
    conversations = load_conversations()

    if not conversations:
        show_message("No conversations available.", style="yellow")
        return

    display_conversations(conversations)

    try:
        conversation_id = int(
            console.input(
                "\n[bold cyan]Enter conversation ID:[/bold cyan] "
            )
        )
    except ValueError:
        show_message("Invalid ID.", style="red")
        return

    conversation = next(
        (
            c for c in conversations
            if c["id"] == conversation_id
        ),
        None
    )

    if conversation is None:
        show_message("Conversation not found.", style="yellow")
        return

    messages = conversation.get("messages", [])

    if not messages:
        show_message(
            "This conversation is empty.",
            title=conversation["title"]
        )
        return

    table = Table(
        title=conversation["title"],
        border_style="cyan",
        show_lines=True
    )

    table.add_column("Speaker", style="cyan")
    table.add_column("Message")
    table.add_column("Time", style="dim")

    for message in messages:
        table.add_row(
            message.get("role", "Unknown"),
            message.get("content", ""),
            message.get("timestamp", "Unknown")
        )

    console.print(table)


def search_conversations():
    conversations = load_conversations()

    query = console.input(
        "\n[bold cyan]Search history:[/bold cyan] "
    ).strip().lower()

    if not query:
        show_message("Search cannot be empty.", style="yellow")
        return

    table = Table(
        title="SEARCH RESULTS",
        border_style="cyan",
        show_lines=True
    )

    table.add_column("ID", style="cyan")
    table.add_column("Conversation")
    table.add_column("Speaker")
    table.add_column("Matching message")

    found = False

    for conversation in conversations:
        for message in conversation.get("messages", []):
            if query in message.get("content", "").lower():
                table.add_row(
                    str(conversation.get("id", "?")),
                    conversation.get("title", "Untitled"),
                    message.get("role", "Unknown"),
                    message.get("content", "")
                )
                found = True

    if found:
        console.print(table)
    else:
        show_message("No matching messages found.", style="yellow")


def delete_conversation():
    conversations = load_conversations()

    if not conversations:
        show_message("No conversations to delete.", style="yellow")
        return

    display_conversations(conversations)

    try:
        conversation_id = int(
            console.input(
                "\n[bold cyan]Enter conversation ID to delete:[/bold cyan] "
            )
        )
    except ValueError:
        show_message("Invalid ID.", style="red")
        return

    updated = [
        c for c in conversations
        if c["id"] != conversation_id
    ]

    if len(updated) == len(conversations):
        show_message("Conversation not found.", style="yellow")
        return

    save_conversations(updated)

    show_message(
        f"Conversation #{conversation_id} deleted.",
        style="green",
        title="SUCCESS"
    )


def clear_history():
    confirmation = console.input(
        "\n[bold yellow]Delete ALL conversations? Type DELETE to confirm:[/bold yellow] "
    )

    if confirmation != "DELETE":
        show_message(
            "Cancelled. No conversations were deleted.",
            style="yellow"
        )
        return

    save_conversations([])

    show_message(
        "Conversation history cleared.",
        style="green",
        title="SUCCESS"
    )


def main():
    initialize()

    while True:
        menu = (
            "[cyan]1.[/cyan] Create conversation\n"
            "[cyan]2.[/cyan] View conversations\n"
            "[cyan]3.[/cyan] Open conversation\n"
            "[cyan]4.[/cyan] Search history\n"
            "[cyan]5.[/cyan] Delete conversation\n"
            "[cyan]6.[/cyan] Clear all history\n"
            "[cyan]0.[/cyan] Return to main menu"
        )

        console.print(
            Panel(
                menu,
                title="[bold cyan]GLUNGUS AI CONVERSATIONS[/bold cyan]",
                border_style="cyan",
                padding=(1, 3)
            )
        )

        choice = console.input(
            "[bold green]Select an option:[/bold green] "
        ).strip()

        if choice == "1":
            create_conversation()
        elif choice == "2":
            list_conversations()
        elif choice == "3":
            view_conversation()
        elif choice == "4":
            search_conversations()
        elif choice == "5":
            delete_conversation()
        elif choice == "6":
            clear_history()
        elif choice == "0":
            show_message("Returning to Glungus AI...")
            break
        else:
            show_message("Invalid option. Try again.", style="yellow")


if __name__ == "__main__":
    main()
