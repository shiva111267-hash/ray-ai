
import os
import requests

TIMEOUT = 30


def get_providers():
    return [
        {
            "name": "provider_a",
            "url": os.getenv("AI_PROVIDER_A_URL"),
            "key": os.getenv("AI_PROVIDER_A_KEY"),
            "model": os.getenv("AI_PROVIDER_A_MODEL")
        },
        {
            "name": "provider_b",
            "url": os.getenv("AI_PROVIDER_B_URL"),
            "key": os.getenv("AI_PROVIDER_B_KEY"),
            "model": os.getenv("AI_PROVIDER_B_MODEL")
        },
        {
            "name": "provider_c",
            "url": os.getenv("AI_PROVIDER_C_URL"),
            "key": os.getenv("AI_PROVIDER_C_KEY"),
            "model": os.getenv("AI_PROVIDER_C_MODEL")
        }
    ]


def get_engine_status():
    providers = get_providers()

    configured = [
        provider["name"]
        for provider in providers
        if all([
            provider["url"],
            provider["key"],
            provider["model"]
        ])
    ]

    return {
        "mode": "automatic_multi_provider",
        "configured_providers": configured,
        "configured_count": len(configured),
        "real_ai_connected": False,
        "verification": "not_tested"
    }


def get_ai_reply(message):
    if not isinstance(message, str) or not message.strip():
        raise ValueError("Message cannot be empty")

    errors = []

    for provider in get_providers():
        if not all([
            provider["url"],
            provider["key"],
            provider["model"]
        ]):
            continue

        try:
            response = requests.post(
                provider["url"],
                headers={
                    "Authorization": "Bearer " + provider["key"],
                    "Content-Type": "application/json"
                },
                json={
                    "model": provider["model"],
                    "messages": [
                        {
                            "role": "user",
                            "content": message
                        }
                    ]
                },
                timeout=TIMEOUT
            )

            response.raise_for_status()
            data = response.json()

            reply = data["choices"][0]["message"]["content"]

            if not isinstance(reply, str) or not reply.strip():
                raise ValueError("Empty AI response")

            return reply.strip()

        except Exception as error:
            errors.append(
                provider["name"] + ": "
                + type(error).__name__
            )

    raise RuntimeError(
        "No AI provider available. " + " | ".join(errors)
    )
