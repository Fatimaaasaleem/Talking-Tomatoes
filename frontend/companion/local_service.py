"""Local adapter connecting the frontend to the existing backend."""

import copy
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import (
    OpenAI,
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    RateLimitError,
)

# frontend/companion/local_service.py
# parents[0] = companion
# parents[1] = frontend
# parents[2] = Talking-Tomatoes (project root)
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

load_dotenv(PROJECT_ROOT / ".env", override=True)

from src.agent.agent import run_agent
from src.agent.prompts import SYSTEM_PROMPT

from src.database.operations import get_user

from src.tools.database_tools import (
    get_user_viewing_history,
    update_user_viewing_rating,
    clear_user_viewing_rating,
)

from src.tools.movie_discovery import (
    get_movie_details,
    get_tv_details,
)

from .service import (
    CompanionError,
    CompanionReply,
    CompanionService,
)


MAX_USER_TURNS = 10

DEFAULT_TOKENHARBOR_BASE_URL = "https://tokenharbor.ai/v1"
GROQ_BASE_URL = "https://api.groq.com/openai/v1"

DEFAULT_TOKENHARBOR_MODEL = "deepseek-v4.1-flash:free"
DEFAULT_GROQ_MODEL = "qwen/qwen3.8-27b"

MEDIA_TOOLS = {
    "search_movie": "movie",
    "discover_movies": "movie",
    "get_similar_movies": "movie",
    "search_tv": "tv",
    "discover_tv": "tv",
    "get_similar_tv": "tv",
}


def build_context_window(
    messages: list[dict],
    max_user_turns: int = MAX_USER_TURNS
) -> list[dict]:
    """Keep the system prompt and the most recent user turns."""

    user_indices = [
        index
        for index, message in enumerate(messages)
        if message.get("role") == "user"
    ]

    if len(user_indices) <= max_user_turns:
        return copy.deepcopy(messages)

    start_index = user_indices[-max_user_turns]

    system_messages = [
        message
        for message in messages
        if message.get("role") == "system"
    ]

    recent_messages = [
        message
        for message in messages[start_index:]
        if message.get("role") != "system"
    ]

    return system_messages + copy.deepcopy(recent_messages)


def extract_media_results(messages: list[dict]) -> list[dict]:
    """Extract media results from the latest relevant tool-call batch."""

    for index in range(len(messages) - 1, -1, -1):
        message = messages[index]

        if message.get("role") != "assistant":
            continue

        tool_calls = message.get("tool_calls", [])
        relevant_calls = {}

        for call in tool_calls:
            function = call.get("function", {})
            function_name = function.get("name")

            if function_name in MEDIA_TOOLS:
                relevant_calls[call["id"]] = MEDIA_TOOLS[function_name]

            elif function_name == "get_personalized_recommendations":
                try:
                    arguments = json.loads(
                        function.get("arguments", "{}")
                    )
                except (json.JSONDecodeError, TypeError):
                    arguments = {}

                media_type = arguments.get("media_type", "movie")

                if media_type in ("movie", "tv"):
                    relevant_calls[call["id"]] = media_type

        if not relevant_calls:
            continue

        media_results = []

        for result_message in messages[index + 1:]:
            tool_call_id = result_message.get("tool_call_id")

            if (
                result_message.get("role") != "tool"
                or tool_call_id not in relevant_calls
            ):
                continue

            try:
                result_data = json.loads(
                    result_message.get("content", "")
                )
            except (json.JSONDecodeError, TypeError):
                continue

            if not isinstance(result_data, list):
                continue

            media_type = relevant_calls[tool_call_id]

            for item in result_data:
                if not isinstance(item, dict):
                    continue

                media_results.append({
                    **item,
                    "media_type": media_type
                })

        return media_results

    return []


class LocalCompanionService(CompanionService):
    """Development adapter with primary and secondary AI providers."""

    def __init__(self, user_id: int):
        self.user_id = user_id

        tokenharbor_api_key = os.getenv("TOKENHARBOR_API_KEY")
        groq_api_key = os.getenv("GROQ_API_KEY")

        if not tokenharbor_api_key:
            raise CompanionError(
                "The application is not configured correctly. "
                "Please check TOKENHARBOR_API_KEY in your .env file."
            )

        try:
            tokenharbor_base_url = os.getenv(
                "TOKENHARBOR_BASE_URL",
                DEFAULT_TOKENHARBOR_BASE_URL
            )

            self.primary_client = OpenAI(
                api_key=tokenharbor_api_key,
                base_url=tokenharbor_base_url,
                timeout=30.0,
                max_retries=0,
            )

            self.primary_model = os.getenv(
                "TOKENHARBOR_MODEL",
                DEFAULT_TOKENHARBOR_MODEL
            )

            self.fallback_client = None
            self.fallback_model = None

            if groq_api_key:
                self.fallback_client = OpenAI(
                    api_key=groq_api_key,
                    base_url=GROQ_BASE_URL,
                    timeout=30.0,
                    max_retries=0,
                )

                self.fallback_model = os.getenv(
                    "GROQ_MODEL",
                    DEFAULT_GROQ_MODEL
                )

            self.client = self.primary_client

            self.user = get_user(user_id)

        except Exception as error:
            raise CompanionError(
                "Could not initialize the companion service. "
                "Please check the API configuration and try again."
            ) from error

        if not self.user:
            raise CompanionError(
                "The development user was not found in the database."
            )

        if self.fallback_client is None:
            print(
                "Groq fallback is not configured. "
                "Token Harbor DeepSeek will be used as the only AI provider.",
                flush=True
            )
        else:
            print(
                "AI providers configured: Token Harbor DeepSeek primary "
                f"({self.primary_model}), Groq secondary "
                f"({self.fallback_model}).",
                flush=True
            )

    def get_username(self) -> str:
        return self.user["username"]

    def new_conversation(self) -> list[dict]:
        return [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

    def get_rated_titles(self) -> list[dict]:
        """Retrieve rated titles with their TMDB metadata."""

        try:
            history = get_user_viewing_history(
                user_id=self.user_id,
                limit=None
            )

            grouped_titles = {}

            for entry in history:
                key = (
                    entry["tmdb_id"],
                    entry["media_type"]
                )

                if key not in grouped_titles:
                    grouped_titles[key] = {
                        "tmdb_id": entry["tmdb_id"],
                        "media_type": entry["media_type"],
                        "watched_at": entry["watched_at"],
                        "personal_rating": None,
                    }

                title = grouped_titles[key]

                if (
                    title["personal_rating"] is None
                    and entry["rating"] is not None
                ):
                    title["personal_rating"] = entry["rating"]

            rated_titles = [
                title
                for title in grouped_titles.values()
                if title["personal_rating"] is not None
            ]

            results = []

            for title in rated_titles:
                tmdb_id = title["tmdb_id"]
                media_type = title["media_type"]

                try:
                    if media_type == "movie":
                        details = get_movie_details(tmdb_id)
                    else:
                        details = get_tv_details(tmdb_id)

                    results.append({
                        "id": tmdb_id,
                        "media_type": media_type,
                        "title": (
                            details.get("title")
                            or details.get("name")
                            or f"Untitled {media_type}"
                        ),
                        "release_date": (
                            details.get("release_date")
                            or details.get("first_air_date")
                        ),
                        "rating": details.get("rating"),
                        "overview": details.get("overview"),
                        "poster_path": details.get("poster_path"),
                        "personal_rating": title["personal_rating"],
                        "watched_at": title["watched_at"],
                    })

                except Exception as error:
                    print(
                        f"Could not retrieve TMDB details for "
                        f"{media_type} {tmdb_id}: {error}",
                        flush=True
                    )

                    results.append({
                        "id": tmdb_id,
                        "media_type": media_type,
                        "title": f"Unknown {media_type} title",
                        "release_date": None,
                        "rating": None,
                        "overview": None,
                        "poster_path": None,
                        "personal_rating": title["personal_rating"],
                        "watched_at": title["watched_at"],
                    })

            results.sort(
                key=lambda item: item.get("watched_at") or "",
                reverse=True
            )

            return results

        except Exception as error:
            raise CompanionError(
                "Could not retrieve your ratings. Please try again."
            ) from error

    def update_rating(
        self,
        tmdb_id: int,
        media_type: str,
        rating: float
    ) -> bool:
        try:
            result = update_user_viewing_rating(
                user_id=self.user_id,
                tmdb_id=tmdb_id,
                media_type=media_type,
                rating=rating,
            )

        except ValueError as error:
            raise CompanionError(
                "Ratings must be a number from 0 to 10."
            ) from error

        except Exception as error:
            raise CompanionError(
                "Could not update the rating. Please try again."
            ) from error

        return result["success"]

    def clear_rating(
        self,
        tmdb_id: int,
        media_type: str
    ) -> bool:
        try:
            result = clear_user_viewing_rating(
                user_id=self.user_id,
                tmdb_id=tmdb_id,
                media_type=media_type,
            )

        except Exception as error:
            raise CompanionError(
                "Could not clear the rating. Please try again."
            ) from error

        return result["success"]

    def send_message(self, messages: list[dict]) -> CompanionReply:
        full_history = copy.deepcopy(messages)
        context_messages = build_context_window(full_history)
        context_start = len(context_messages)

        try:
            reply, context_messages = run_agent(
                client=self.primary_client,
                model=self.primary_model,
                fallback_client=self.fallback_client,
                fallback_model=self.fallback_model,
                messages=context_messages,
                user_id=self.user_id,
            )

            new_messages = context_messages[context_start:]

            full_history.extend(
                copy.deepcopy(new_messages)
            )

            return CompanionReply(
                text=reply,
                messages=full_history,
                media_results=extract_media_results(new_messages),
            )

        except APITimeoutError as error:
            raise CompanionError(
                "The AI providers did not respond in time. Please try again."
            ) from error

        except APIConnectionError as error:
            raise CompanionError(
                "Could not connect to the AI providers. Please try again."
            ) from error

        except AuthenticationError as error:
            raise CompanionError(
                "AI provider authentication failed. "
                "Please check the API keys."
            ) from error

        except RateLimitError as error:
            print(
                f"AI provider rate limit error: {error}",
                flush=True
            )
            raise CompanionError(
                "Both AI providers are currently rate-limited. "
                "Please wait a moment and try again."
            ) from error

        except APIStatusError as error:
            print(
                f"AI provider API error [{error.status_code}]: {error}",
                flush=True
            )

            try:
                print(
                    "Response:",
                    error.response.text,
                    flush=True
                )
            except Exception:
                pass

            if error.status_code == 503:
                message = (
                    "The AI providers are temporarily experiencing "
                    "high demand. Please try again shortly."
                )
            else:
                message = (
                    "The AI provider returned an error. "
                    "Please try again later."
                )

            raise CompanionError(message) from error

        except Exception as error:
            print(
                f"Unexpected agent error: "
                f"{type(error).__name__}: {error}",
                flush=True
            )

            raise CompanionError(
                "Something went wrong while processing your request."
            ) from error