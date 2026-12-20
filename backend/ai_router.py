
import os

def get_engine_status():
    mode = os.getenv("AI_MODE", "hybrid").lower()
    return {
        "mode": mode,
        "cloud_configured": False,
        "local_configured": False,
        "real_ai_connected": False
    }

def get_ai_reply(message):
    message = message.strip()

    if not message:
        raise ValueError("Message cannot be empty.")

    mode = os.getenv("AI_MODE", "hybrid").lower()

    if mode == "cloud":
        return cloud_reply(message)

    if mode == "local":
        return local_reply(message)

    if mode == "hybrid":
        errors = []

        try:
            return cloud_reply(message)
        except Exception as error:
            errors.append("Cloud: " + str(error))

        try:
            return local_reply(message)
        except Exception as error:
            errors.append("Local: " + str(error))

        raise RuntimeError(
            "No AI engine available. " + " | ".join(errors)
        )

    raise ValueError("Invalid AI_MODE configuration.")

def cloud_reply(message):
    raise RuntimeError("Cloud AI model is not connected.")

def local_reply(message):
    raise RuntimeError("Local AI model is not connected.")
