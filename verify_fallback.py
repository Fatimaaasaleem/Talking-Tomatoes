
import httpx
from unittest.mock import Mock
from openai import APITimeoutError

from frontend.companion.local_service import LocalCompanionService


def main():
    print("Initializing Talking Tomatoes...")

    service = LocalCompanionService(user_id=2)

    if service.fallback_client is None:
        print("ERROR: Groq is not configured.")
        return

    print("Primary: Token Harbor")
    print("Fallback: Groq")
    print("\nSimulating Token Harbor timeout...")

    request = httpx.Request(
        "POST",
        "https://tokenharbor.ai/v1/chat/completions"
    )

    service.primary_client.chat.completions.create = Mock(
        side_effect=APITimeoutError(request=request)
    )

    messages = service.new_conversation()
    messages.append({
        "role": "user",
        "content": "Reply with exactly this sentence: GROQ FALLBACK VERIFIED."
    })

    print("\nSending request...\n")

    try:
        result = service.send_message(messages)

        print("SUCCESS!")
        print("Response:", result.text)
        print("\nToken Harbor was bypassed.")
        print("Groq successfully handled the request.")

    except Exception as error:
        print("FALLBACK TEST FAILED")
        print(type(error).__name__, error)


if __name__ == "__main__":
    main()
