
import json
import os
from getpass import getpass

from dotenv import set_key, load_dotenv

from config import (
    PREFERENCES_FILE,
    DEFAULT_PREFERENCES,
    ENV_FILE,
    initialize
)


def load_preferences():
    initialize()

    if not PREFERENCES_FILE.exists():
        save_preferences(DEFAULT_PREFERENCES.copy())

    try:
        with open(PREFERENCES_FILE, "r", encoding="utf-8") as file:
            stored = json.load(file)

        if not isinstance(stored, dict):
            raise ValueError("Invalid preferences format.")

        preferences = DEFAULT_PREFERENCES.copy()
        preferences.update(stored)

        return preferences

    except (json.JSONDecodeError, ValueError):
        print("Warning: Preferences file is corrupted.")
        return DEFAULT_PREFERENCES.copy()


def save_preferences(preferences):
    initialize()

    temp_file = str(PREFERENCES_FILE) + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(
            preferences,
            file,
            indent=4,
            ensure_ascii=False
        )

    os.replace(temp_file, PREFERENCES_FILE)


def change_setting(key, label):
    preferences = load_preferences()

    print(f"\nCurrent {label}: {preferences[key]}")
    value = input(f"New {label}: ").strip()

    if not value:
        print("No changes made.")
        return

    preferences[key] = value
    save_preferences(preferences)

    print(f"{label} updated successfully!")


def change_api_key():
    print("\n--- API KEY CONFIGURATION ---")

    current_key = os.getenv("OPENAI_API_KEY")

    if current_key:
        print("API key: Configured")
    else:
        print("API key: Not configured")

    key = getpass("Enter new OpenAI API key: ").strip()

    if not key:
        print("No changes made.")
        return

    if key == "YOUR_API_KEY_HERE":
        print("Please enter a real API key.")
        return

    ENV_FILE.parent.mkdir(parents=True, exist_ok=True)

    if not ENV_FILE.exists():
        ENV_FILE.touch()

    set_key(str(ENV_FILE), "OPENAI_API_KEY", key)

    os.environ["OPENAI_API_KEY"] = key
    load_dotenv(dotenv_path=ENV_FILE, override=True)

    print("API key saved successfully!")


def show_settings():
    preferences = load_preferences()

    print("\n--- GLUNGUS AI SETTINGS ---")

    for key, value in preferences.items():
        print(f"{key.replace('_', ' ').title()}: {value}")

    print(
        "API Key: "
        + ("Configured" if os.getenv("OPENAI_API_KEY") else "Not configured")
    )


def settings_menu():
    while True:
        preferences = load_preferences()

        api_status = (
            "Configured"
            if os.getenv("OPENAI_API_KEY")
            else "Not configured"
        )

        print("\n" + "=" * 38)
        print("       GLUNGUS AI SETTINGS")
        print("=" * 38)
        print(f"1. Personality: {preferences['personality']}")
        print("2. Custom instructions")
        print(f"3. Response style: {preferences['response_style']}")
        print(f"4. Response length: {preferences['response_length']}")
        print(f"5. AI provider: {preferences['provider']}")
        print(f"6. AI model: {preferences['model']}")
        print(f"7. API key: {api_status}")
        print("8. View all settings")
        print("9. Reset settings")
        print("0. Return")
        print("=" * 38)

        choice = input("Select an option: ").strip()

        if choice == "1":
            change_setting("personality", "personality")

        elif choice == "2":
            change_setting("instructions", "custom instructions")

        elif choice == "3":
            change_setting("response_style", "response style")

        elif choice == "4":
            change_setting("response_length", "response length")

        elif choice == "5":
            change_setting("provider", "AI provider")

        elif choice == "6":
            change_setting("model", "AI model")

        elif choice == "7":
            change_api_key()

        elif choice == "8":
            show_settings()

        elif choice == "9":
            confirmation = input(
                "Reset all settings? Type RESET: "
            )

            if confirmation == "RESET":
                save_preferences(DEFAULT_PREFERENCES.copy())
                print("Settings restored to defaults.")
            else:
                print("Cancelled.")

        elif choice == "0":
            break

        else:
            print("Invalid option.")
