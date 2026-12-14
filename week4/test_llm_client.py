from types import SimpleNamespace
import pytest
import httpx
from openai import APITimeoutError, APIConnectionError, AuthenticationError
from llm_client import LLMClient


def test_chat_success(monkeypatch):
    llm = LLMClient(
        api_key="fake_api_key",
        base_url="https://example.com/v1",
        model="fake_model"
    )

    def fake_create(**kwargs):
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content="你好"
                    )
                )
            ],
            usage=None
        )

    monkeypatch.setattr(llm.client.chat.completions, "create", fake_create)
    result = llm.chat(
        [
            {
                "role": "user",
                "content": "你好"
            }
        ]
    )
    assert result == "你好"


def test_chat_timeout(monkeypatch):
    def fake_create(**kwargs):
        raise APITimeoutError(
            request=httpx.Request(
                "POST",
                "https://example.com/v1/chat/completions"
            )
        )

    llm = LLMClient(
        api_key="fake_api_key",
        base_url="https://example.com/v1",
        model="fake_model"
    )
    monkeypatch.setattr(llm.client.chat.completions, "create", fake_create)
    with pytest.raises(APITimeoutError):
        llm.chat(
            [
                {
                    "role": "user",
                    "content": "你好"
                }
            ]
        )


def test_chat_connection_error(monkeypatch):
    def fake_create(**kwargs):
        raise APIConnectionError(
            request=httpx.Request(
                "POST",
                "https://example.com/v1/chat/completions"
            )
        )

    llm = LLMClient(
        api_key="fake_api_key",
        base_url="https://example.com/v1",
        model="fake_model"
    )
    monkeypatch.setattr(llm.client.chat.completions, "create", fake_create)
    with pytest.raises(APIConnectionError):
        llm.chat(
            [
                {
                    "role": "user",
                    "content": "你好"
                }
            ]
        )


def test_chat_empty_content(monkeypatch):
    def fake_create(**kwargs):
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content=""
                    )
                )

            ],
            usage=None
        )

    llm = LLMClient(
        api_key="fake_api_key",
        base_url="https://example.com/v1",
        model="fake_model"
    )
    monkeypatch.setattr(llm.client.chat.completions, "create", fake_create)
    with pytest.raises(ValueError):
        llm.chat(
            [
                {
                    "role": "user",
                    "content": "你好"
                }
            ]
        )


def test_chat_auth_error(monkeypatch):
    def fake_create(**kwargs):
        request = httpx.Request(

            "POST",
            "https://example.com/v1/chat/completions"

        )
        response = httpx.Response(
            status_code=401,
            request=request
        )
        raise AuthenticationError(
            "Unauthorized",
            response=response,
            body=None
        )
    llm = LLMClient(
        api_key="fake_api_key",
        base_url="https://example.com/v1",
        model="fake_model"
    )
    monkeypatch.setattr(llm.client.chat.completions, "create", fake_create)
    with pytest.raises(AuthenticationError) as exc_info:
        llm.chat(
            [
                {
                    "role": "user",
                    "content":"你好"
                }
            ]
        )

    assert exc_info.value.status_code == 401


def test_chat_json_mode(monkeypatch):
    def fake_create(**kwargs):
        assert kwargs.get("response_format") == {"type": "json_object"}
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content='{"key": "value"}'
                    )
                )
            ],
            usage=None
        )

    llm = LLMClient(
        api_key="fake_api_key",
        base_url="https://example.com/v1",
        model="fake_model",

    )
    monkeypatch.setattr(llm.client.chat.completions, "create", fake_create)
    result = llm.chat(
        [
            {
                "role": "user",
                "content":"你好"
            }
        ],
        json_mode=True
    )
    assert result =='{"key": "value"}'