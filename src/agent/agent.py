"""Talking Tomatoes tool-calling agent."""

import json

from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    RateLimitError,
)

from src.agent.tool_executor import (
    execute_tool,
    WRITE_TOOLS,
    confirm_pending_action,
    cancel_pending_action,
)

from src.agent.confirmation import get_pending_action

from src.tools.tool_schemas import (
    SUPPORTED_GENRES_TOOL,
    SEARCH_MOVIE_TOOL,
    SEARCH_TV_TOOL,
    DISCOVER_MOVIES_TOOL,
    DISCOVER_TV_TOOL,
    GET_MOVIE_DETAILS_TOOL,
    GET_TV_DETAILS_TOOL,
    GET_SIMILAR_MOVIES_TOOL,
    GET_SIMILAR_TV_TOOL,
    GET_USER_PREFERENCES_TOOL,
    GET_USER_LIBRARY_TOOL,
    GET_USER_VIEWING_HISTORY_TOOL,
    GET_USER_RECOMMENDATION_FEEDBACK_TOOL,
    GET_PERSONALIZED_RECOMMENDATIONS_TOOL,
    GET_SPOILER_SAFE_TV_EPISODE_DETAILS_TOOL,
    GET_SPOILER_SAFE_TV_SEASON_DETAILS_TOOL,
    UPDATE_USER_PREFERENCES_TOOL,
    ADD_USER_GENRE_PREFERENCE_TOOL,
    REMOVE_USER_GENRE_PREFERENCE_TOOL,
    ADD_USER_LIBRARY_ENTRY_TOOL,
    UPDATE_USER_LIBRARY_STATUS_TOOL,
    UPDATE_USER_FAVOURITE_TOOL,
    REMOVE_USER_LIBRARY_ENTRY_TOOL,
    UPDATE_USER_VIEWING_PROGRESS_TOOL,
    RECORD_USER_VIEWING_HISTORY_TOOL,
    UPDATE_USER_VIEWING_RATING_TOOL,
    CLEAR_USER_VIEWING_RATING_TOOL,
    RECORD_RECOMMENDATION_FEEDBACK_TOOL,
    REMOVE_USER_RECOMMENDATION_FEEDBACK_TOOL,
)


MODEL = "deepseek-v4.1-flash:free"
MAX_ITERATIONS = 5

RETRYABLE_STATUS_CODES = {
    408,
    409,
    425,
    429,
    500,
    502,
    503,
    504,
}


AVAILABLE_SCHEMAS = [
    SUPPORTED_GENRES_TOOL,
    SEARCH_MOVIE_TOOL,
    SEARCH_TV_TOOL,
    DISCOVER_MOVIES_TOOL,
    DISCOVER_TV_TOOL,
    GET_MOVIE_DETAILS_TOOL,
    GET_TV_DETAILS_TOOL,
    GET_SIMILAR_MOVIES_TOOL,
    GET_SIMILAR_TV_TOOL,

    GET_USER_PREFERENCES_TOOL,
    GET_USER_LIBRARY_TOOL,
    GET_USER_VIEWING_HISTORY_TOOL,
    GET_USER_RECOMMENDATION_FEEDBACK_TOOL,
    GET_PERSONALIZED_RECOMMENDATIONS_TOOL,

    GET_SPOILER_SAFE_TV_EPISODE_DETAILS_TOOL,
    GET_SPOILER_SAFE_TV_SEASON_DETAILS_TOOL,

    UPDATE_USER_PREFERENCES_TOOL,
    ADD_USER_GENRE_PREFERENCE_TOOL,
    REMOVE_USER_GENRE_PREFERENCE_TOOL,
    ADD_USER_LIBRARY_ENTRY_TOOL,
    UPDATE_USER_LIBRARY_STATUS_TOOL,
    UPDATE_USER_FAVOURITE_TOOL,
    REMOVE_USER_LIBRARY_ENTRY_TOOL,
    UPDATE_USER_VIEWING_PROGRESS_TOOL,
    RECORD_USER_VIEWING_HISTORY_TOOL,
    UPDATE_USER_VIEWING_RATING_TOOL,
    CLEAR_USER_VIEWING_RATING_TOOL,
    RECORD_RECOMMENDATION_FEEDBACK_TOOL,
    REMOVE_USER_RECOMMENDATION_FEEDBACK_TOOL,
]


def _is_retryable_provider_error(error):
    """Check whether a provider failure should trigger fallback."""

    if isinstance(
        error,
        (APITimeoutError, APIConnectionError, RateLimitError)
    ):
        return True

    if isinstance(error, APIStatusError):
        return error.status_code in RETRYABLE_STATUS_CODES

    return False


# ==========================================
# CONFIRMATION HANDLING
# ==========================================

def handle_pending_confirmation(messages, user_id):
    """Handle yes/no replies before sending anything to the LLM."""

    if user_id is None or not messages:
        return None

    pending_action = get_pending_action(user_id)

    if pending_action is None:
        return None

    last_message = messages[-1]

    if last_message.get("role") != "user":
        return None

    user_reply = (
        last_message.get("content") or ""
    ).strip().lower()

    if user_reply not in (
        "yes", "y", "confirm", "no", "n", "cancel"
    ):
        return None

    if user_reply in ("no", "n", "cancel"):

        cancel_pending_action(user_id)

        response_text = (
            "No problem. I've cancelled the requested change."
        )

    else:

        result = confirm_pending_action(
            user_id=user_id,
            action_id=pending_action["action_id"]
        )

        if not result["success"]:

            response_text = (
                "I couldn't complete that change: "
                f"{result.get('message', 'Unknown error')}"
            )

        elif (
            isinstance(result.get("result"), dict)
            and result["result"].get("success") is False
        ):

            response_text = (
                "I couldn't make that change because no matching "
                "record was found in your data."
            )

        else:

            response_text = (
                "Done! Your requested change has been saved successfully."
            )

    messages.append({
        "role": "assistant",
        "content": response_text
    })

    return response_text, messages


# ==========================================
# AGENT EXECUTION
# ==========================================

def run_agent(
    client,
    messages,
    user_id=None,
    model=MODEL,
    fallback_client=None,
    fallback_model=None,
):
    """Run the agent with automatic secondary-provider fallback."""

    confirmation_response = handle_pending_confirmation(
        messages,
        user_id
    )

    if confirmation_response is not None:
        return confirmation_response

    active_client = client
    active_model = model

    fallback_available = (
        fallback_client is not None
        and bool(fallback_model)
    )

    provider_switched = False

    for iteration in range(MAX_ITERATIONS):

        while True:

            try:

                response = active_client.chat.completions.create(
                    model=active_model,
                    messages=messages,
                    tools=AVAILABLE_SCHEMAS,
                    tool_choice="auto"
                )

                break

            except Exception as error:

                if (
                    fallback_available
                    and not provider_switched
                    and _is_retryable_provider_error(error)
                ):

                    active_client = fallback_client
                    active_model = fallback_model
                    provider_switched = True

                    print(
                        "Primary AI provider failed. Switching to "
                        f"secondary model: {active_model}. "
                        f"Reason: {type(error).__name__}",
                        flush=True
                    )

                    continue

                raise

        message = response.choices[0].message

        # ======================================
        # NORMAL ASSISTANT RESPONSE
        # ======================================

        if not message.tool_calls:

            messages.append({
                "role": "assistant",
                "content": message.content
            })

            return message.content, messages

        tool_calls = message.tool_calls

        write_calls = [
            tool_call
            for tool_call in tool_calls
            if tool_call.function.name in WRITE_TOOLS
        ]

        # ======================================
        # PREVENT MULTIPLE WRITE OPERATIONS
        # ======================================

        if write_calls and len(tool_calls) > 1:

            messages.append(
                message.model_dump(exclude_none=True)
            )

            for tool_call in tool_calls:

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps({
                        "error": (
                            "A database write must be the only "
                            "tool call in a turn. Please request "
                            "one change at a time."
                        )
                    })
                })

            response_text = (
                "I can handle one database change at a time. "
                "Please tell me which change you'd like first."
            )

            messages.append({
                "role": "assistant",
                "content": response_text
            })

            return response_text, messages

        # ======================================
        # EXECUTE TOOL CALLS
        # ======================================

        messages.append(
            message.model_dump(exclude_none=True)
        )

        pending_confirmation = False

        for tool_call in tool_calls:

            try:

                tool_result = execute_tool(
                    tool_call,
                    user_id=user_id
                )

            except Exception as error:

                tool_result = json.dumps({
                    "error": str(error)
                })

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": tool_result
            })

            try:

                result_data = json.loads(tool_result)

            except (json.JSONDecodeError, TypeError):

                result_data = None

            if (
                isinstance(result_data, dict)
                and result_data.get("pending_confirmation")
            ):

                pending_confirmation = True

        # ======================================
        # DATABASE WRITE CONFIRMATION
        # ======================================

        if pending_confirmation:

            response_text = (
                "I'm ready to perform the requested change. "
                "Please review the proposed action and reply "
                "'yes' to confirm or 'no' to cancel."
            )

            messages.append({
                "role": "assistant",
                "content": response_text
            })

            return response_text, messages

    raise RuntimeError(
        "Agent exceeded maximum iterations."
    )