
import os
from ai_router import get_ai_reply
def get_ai_reply(message):
    mode = os.getenv("AI_MODE", "cloud").lower()

    if mode == "cloud":
        return cloud_reply(message)

    if mode == "local":
        return local_reply(message)

    if mode == "hybrid":
        try:
            return cloud_reply(message)
        except Exception:
            return local_reply(message)

    return "AI mode configuration error."

def cloud_reply(message):
    # Cloud AI connection will be added in the next step.
    raise RuntimeError("Cloud AI is not configured yet.")

def local_reply(message):
    # Local AI connection will be added later.
    raise RuntimeError("Local AI is not configured yet.")
