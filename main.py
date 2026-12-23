
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

import config
import ai
import memory_tools
import conversation_tools
import preferences


console = Console()


def show_banner():
    console.print(
        Panel(
            "[bold cyan]GLUNGUS AI[/bold cyan]\n"
            "[dim]Your personal AI assistant[/dim]\n"
            f"[dim]Version {config.VERSION}[/dim]",
            border_style="cyan",
            padding=(1, 4)
        )
    )


def show_help():
    table = Table(
        title="GLUNGUS AI COMMANDS",
        border_style="cyan"
    )

    table.add_column("Command", style="cyan")
    table.add_column("Description")

    commands = [
        ("-settings", "Open application settings"),
        ("-memory", "Open memory manager"),
        ("-history", "Open conversation manager"),
        ("-status", "Show application status"),
        ("-help", "Display available commands"),
        ("-exit", "Close Glungus AI")
    ]

    for command, description in commands:
        table.add_row(command, description)

    console.print(table)


def show_status():
    preferences_data = preferences.load_preferences()
    engine = ai.get_engine_status()

    table = Table(
        title=f"GLUNGUS AI v{config.VERSION}",
        border_style="cyan"
    )

    table.add_column("Component", style="cyan")
    table.add_column("Status")

    table.add_row("Application", "[green]Running[/green]")
    table.add_row("Memory", "[green]Available[/green]")
    table.add_row("Conversation history", "[green]Available[/green]")

    table.add_row(
        "Personality",
        preferences_data["personality"]
    )

    table.add_row(
        "AI provider",
        engine["provider"]
    )

    engine_status = (
        "[green]Configured[/green]"
        if engine["connected"]
        else "[yellow]Not configured[/yellow]"
    )

    table.add_row("AI engine", engine_status)

    console.print(table)

    if not engine["connected"]:
        console.print(
            f"[dim]{engine['message']}[/dim]"
        )


def handle_command(command):
    if command == "-exit":
        console.print(
            "\n[bold cyan]GLUNGUS AI:[/bold cyan] "
            "See you next time!"
        )
        return False

    elif command == "-settings":
        preferences.settings_menu()

    elif command == "-memory":
        memory_tools.main()

    elif command == "-history":
        conversation_tools.main()

    elif command == "-status":
        show_status()

    elif command == "-help":
        show_help()

    else:
        console.print(
            f"[yellow]Unknown command: {command}[/yellow]"
        )

    return True


def main():
    config.initialize()

    show_banner()

    console.print(
        "\n[bold green]Glungus AI:[/bold green] "
        "Hello! I'm Glungus AI, your personal assistant."
    )

    console.print(
        "\n[dim]Use -help to see available commands.[/dim]"
    )

    running = True

    while running:
        try:
            user_input = console.input(
                "\n[bold green]You:[/bold green] "
            )

            message = user_input.strip()

            if not message:
                continue

            if message.startswith("-"):
                running = handle_command(message.lower())
                continue

            status = ai.get_engine_status()

            if not status["connected"]:
                console.print(
                    "\n[yellow]Glungus AI:[/yellow] "
                    f"{status['message']}"
                )
                continue

            console.print(
                "\n[bold cyan]Glungus AI:[/bold cyan]"
            )

            with console.status(
                "[cyan]Glungus is thinking...[/cyan]"
            ):
                answer = ai.generate_response(message)

            console.print(answer, markup=False)

        except KeyboardInterrupt:
            console.print(
                "\n[yellow]Exiting GLUNGUS AI...[/yellow]"
            )
            break

        except EOFError:
            console.print(
                "\n[yellow]Exiting GLUNGUS AI...[/yellow]"
            )
            break

        except Exception as error:
            console.print(
                f"\n[red]An error occurred:[/red] {error}"
            )


if __name__ == "__main__":
    main()
