
import os

from dotenv import load_dotenv
from openai import OpenAI

from config import ENV_FILE
from preferences import load_preferences


load_dotenv(dotenv_path=ENV_FILE)


def get_engine_status():
    preferences = load_preferences()

    provider = preferences.get("provider", "Not configured")
    model = preferences.get("model", "Not configured")

    api_key = os.getenv("OPENAI_API_KEY")

    if provider.lower() != "openai":
        return {
            "connected": False,
            "provider": provider,
            "model": model,
            "message": "OpenAI is not selected as the provider."
        }

    if not api_key:
        return {
            "connected": False,
            "provider": provider,
            "model": model,
            "message": "OPENAI_API_KEY is missing from .env."
        }

    if model == "Not configured":
        return {
            "connected": False,
            "provider": provider,
            "model": model,
            "message": "No AI model configured."
        }

    return {
        "connected": True,
        "provider": provider,
        "model": model,
        "message": "API credentials configured."
    }


def build_instructions(preferences, memories=None):
    instructions = [
        "You are Glungus AI, a personal AI assistant.",
        f"Personality: {preferences.get('personality', 'Friendly, humorous and helpful')}.",
        f"Response style: {preferences.get('response_style', 'Balanced')}.",
        f"Response length: {preferences.get('response_length', 'Medium')}.",
    ]

    custom = preferences.get("instructions", "").strip()

    if custom:
        instructions.append(
            f"Additional user instructions: {custom}"
        )

    if memories:
        instructions.append(
            "\nRelevant saved memories:\n" + str(memories)
        )

    return "\n".join(instructions)


def generate_response(message, conversation_history=None, memories=None):
    status = get_engine_status()

    if not status["connected"]:
        raise RuntimeError(status["message"])

    preferences = load_preferences()

    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY")
    )

    input_messages = []

    if conversation_history:
        for entry in conversation_history:
            if not isinstance(entry, dict):
                continue

            role = entry.get("role")
            content = entry.get("content")

            if role in ("user", "assistant") and content:
                input_messages.append({
                    "role": role,
                    "content": str(content)
                })

    input_messages.append({
        "role": "user",
        "content": message
    })

    response = client.responses.create(
        model=status["model"],
        instructions=build_instructions(
            preferences,
            memories
        ),
        input=input_messages
    )

    answer = response.output_text.strip()

    if not answer:
        raise RuntimeError("The AI returned an empty response.")

    return answer
