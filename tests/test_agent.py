import json
import pytest
import httpx

from unittest.mock import Mock
from types import SimpleNamespace

from openai import APIStatusError, APITimeoutError

from src.agent.agent import run_agent


def test_agent_returns_normal_response():
    client = Mock()

    message = Mock()
    message.tool_calls = None
    message.content = "Hello! I am Talking Tomatoes."

    client.chat.completions.create.return_value.choices = [
        Mock(message=message)
    ]

    messages = [{"role": "user", "content": "Hello"}]

    response, updated_messages = run_agent(client, messages)

    assert response == "Hello! I am Talking Tomatoes."
    assert updated_messages[-1]["role"] == "assistant"


def test_agent_stops_after_max_iterations():
    client = Mock()

    tool_call = SimpleNamespace(
        id="call_123",
        function=SimpleNamespace(
            name="unknown_tool",
            arguments="{}"
        )
    )

    message = Mock()
    message.tool_calls = [tool_call]
    message.model_dump.return_value = {
        "role": "assistant",
        "tool_calls": [{"id": "call_123"}]
    }

    client.chat.completions.create.return_value.choices = [
        Mock(message=message)
    ]

    messages = [{"role": "user", "content": "Find me a movie"}]

    with pytest.raises(RuntimeError, match="maximum iterations"):
        run_agent(client, messages)

    assert client.chat.completions.create.call_count == 5


def test_agent_completes_tool_call_cycle():
    client = Mock()

    tool_call = SimpleNamespace(
        id="call_123",
        function=SimpleNamespace(
            name="list_supported_genres",
            arguments="{}"
        )
    )

    tool_message = Mock()
    tool_message.tool_calls = [tool_call]
    tool_message.model_dump.return_value = {
        "role": "assistant",
        "tool_calls": [{"id": "call_123"}]
    }

    final_message = Mock()
    final_message.tool_calls = None
    final_message.content = "Our supported genres are Action, Comedy and Drama."

    client.chat.completions.create.side_effect = [
        Mock(choices=[Mock(message=tool_message)]),
        Mock(choices=[Mock(message=final_message)])
    ]

    messages = [{"role": "user", "content": "What genres do you support?"}]

    response, updated_messages = run_agent(client, messages)

    assert response == final_message.content

    tool_results = [
        message for message in updated_messages
        if message["role"] == "tool"
    ]

    assert len(tool_results) == 1
    assert tool_results[0]["tool_call_id"] == "call_123"

    assert json.loads(tool_results[0]["content"]) == [
        "Action",
        "Comedy",
        "Drama",
        "Horror",
        "Romance",
        "Sci-Fi",
        "Thriller"
    ]

    assert client.chat.completions.create.call_count == 2


def test_agent_handles_tool_execution_error():
    client = Mock()

    tool_call = SimpleNamespace(
        id="call_error",
        function=SimpleNamespace(
            name="unknown_tool",
            arguments="{}"
        )
    )

    tool_message = Mock()
    tool_message.tool_calls = [tool_call]
    tool_message.model_dump.return_value = {
        "role": "assistant",
        "tool_calls": [{"id": "call_error"}]
    }

    final_message = Mock()
    final_message.tool_calls = None
    final_message.content = "Sorry, I couldn't retrieve that information."

    client.chat.completions.create.side_effect = [
        Mock(choices=[Mock(message=tool_message)]),
        Mock(choices=[Mock(message=final_message)])
    ]

    messages = [{"role": "user", "content": "Find me a movie"}]

    response, updated_messages = run_agent(client, messages)

    assert response == final_message.content

    tool_results = [
        message for message in updated_messages
        if message["role"] == "tool"
    ]

    assert len(tool_results) == 1
    assert tool_results[0]["tool_call_id"] == "call_error"

    error_result = json.loads(tool_results[0]["content"])

    assert "error" in error_result
    assert "Unknown tool" in error_result["error"]

    assert client.chat.completions.create.call_count == 2


# ==========================================
# AUTOMATIC PROVIDER FALLBACK TESTS
# ==========================================

def test_primary_provider_success_does_not_use_fallback():
    primary = Mock()
    fallback = Mock()

    message = Mock()
    message.tool_calls = None
    message.content = "Response from primary."

    primary.chat.completions.create.return_value.choices = [
        Mock(message=message)
    ]

    messages = [{"role": "user", "content": "Hello"}]

    response, _ = run_agent(
        primary,
        messages,
        fallback_client=fallback,
        fallback_model="groq-test-model"
    )

    assert response == "Response from primary."
    primary.chat.completions.create.assert_called_once()
    fallback.chat.completions.create.assert_not_called()


def test_primary_503_triggers_fallback():
    primary = Mock()
    fallback = Mock()

    request = httpx.Request("POST", "https://example.com")
    response = httpx.Response(503, request=request)

    primary.chat.completions.create.side_effect = APIStatusError(
        "Service unavailable",
        response=response,
        body=None
    )

    message = Mock()
    message.tool_calls = None
    message.content = "Response from Groq."

    fallback.chat.completions.create.return_value.choices = [
        Mock(message=message)
    ]

    messages = [{"role": "user", "content": "Hello"}]

    result, _ = run_agent(
        primary,
        messages,
        fallback_client=fallback,
        fallback_model="groq-test-model"
    )

    assert result == "Response from Groq."
    primary.chat.completions.create.assert_called_once()
    fallback.chat.completions.create.assert_called_once()


def test_primary_timeout_triggers_fallback():
    primary = Mock()
    fallback = Mock()

    request = httpx.Request("POST", "https://example.com")

    primary.chat.completions.create.side_effect = APITimeoutError(
        request=request
    )

    message = Mock()
    message.tool_calls = None
    message.content = "Groq handled the request."

    fallback.chat.completions.create.return_value.choices = [
        Mock(message=message)
    ]

    messages = [{"role": "user", "content": "Hello"}]

    result, _ = run_agent(
        primary,
        messages,
        fallback_client=fallback,
        fallback_model="groq-test-model"
    )

    assert result == "Groq handled the request."
    fallback.chat.completions.create.assert_called_once()


def test_fallback_failure_propagates_error():
    primary = Mock()
    fallback = Mock()

    request = httpx.Request("POST", "https://example.com")

    primary.chat.completions.create.side_effect = APITimeoutError(
        request=request
    )

    fallback.chat.completions.create.side_effect = RuntimeError(
        "Groq is unavailable"
    )

    messages = [{"role": "user", "content": "Hello"}]

    with pytest.raises(RuntimeError, match="Groq is unavailable"):
        run_agent(
            primary,
            messages,
            fallback_client=fallback,
            fallback_model="groq-test-model"
        )

    primary.chat.completions.create.assert_called_once()
    fallback.chat.completions.create.assert_called_once()