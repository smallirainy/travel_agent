from json import JSONDecodeError

import httpx
import asyncio
import pytest

from pydantic import ValidationError
from pathlib import Path

import weather_client


# 6个单元测试


# 正常返回
def test_success(monkeypatch):
    def fake_get(*args, **kwargs):
        assert kwargs["params"]["latitude"] == 52.52
        assert kwargs["params"]["longitude"] == 13.41
        assert kwargs["timeout"] == weather_client.TIMEOUT_DEFAULT
        return httpx.Response(
            status_code=200,
            json={
                "hourly":
                    {
                        "temperature_2m": [20.5, 21.0]
                    }
            },
            request=httpx.Request("GET",weather_client.WEATHER_URL)
        )


    monkeypatch.setattr(weather_client.httpx, "get", fake_get)
    result = weather_client.get_weather(latitude=52.52, longitude=13.41)
    assert result == [20.5, 21.0]


# 超时重试
def test_timeout(monkeypatch):
    # set a caculator for retry
    count = 0

    def fake_get(*args, **kwargs):
        nonlocal count
        count += 1
        raise httpx.TimeoutException("Timeout")
    monkeypatch.setattr(weather_client.httpx,"get",fake_get)
    # skip the sleep step during the test
    monkeypatch.setattr(weather_client.time, "sleep", lambda skip_sleep: None)
    # param in the raises is just an expectation of exception type
    with pytest.raises(httpx.TimeoutException):
        weather_client.get_weather(latitude=52.52, longitude=13.41)
    assert count == weather_client.MAX_RETRIES
# 超时重试后成功
def test_timeout_then_success(monkeypatch):
    count = 0
    def fake_get(*args,**kwargs):
        nonlocal count
        count += 1
        if count < 3:
            raise httpx.TimeoutException("Timeout")
        else:
            return httpx.Response(
                status_code=200,
                json={
                    "hourly": {
                        "temperature_2m": [20.5, 21.0]
                    }
                },
                request=httpx.Request("GET", weather_client.WEATHER_URL)
            )
    monkeypatch.setattr(weather_client.httpx,"get",fake_get)
    monkeypatch.setattr(weather_client.time,"sleep",lambda skip_sleep:None)

    result = weather_client.get_weather(latitude=52.52, longitude=13.41)
    assert count == 3
    assert result == [20.5, 21.0]

# 网络错误重试
def test_network_error(monkeypatch):
    count = 0
    def fake_get(*args,**kwargs):
        nonlocal count
        count += 1
        raise httpx.NetworkError(message="Network error")
    monkeypatch.setattr(weather_client.httpx, "get", fake_get)
    monkeypatch.setattr(weather_client.time,"sleep", lambda skip_sleep: None)

    with pytest.raises(httpx.NetworkError):
        weather_client.get_weather(latitude=52.52, longitude=13.41)
    assert count == weather_client.MAX_RETRIES


# HTTP状态码异常
def test_http_status_exception(monkeypatch):
    count = 0
    def fake_get(*args, **kwargs):
        nonlocal count
        count += 1

        return httpx.Response(
            status_code=404,
            request=httpx.Request("GET",weather_client.WEATHER_URL)
        )
    monkeypatch.setattr(weather_client.httpx,"get",fake_get)
    with pytest.raises(httpx.HTTPStatusError) as exc_info:
        weather_client.get_weather(latitude=52.52,longitude=13.41)
    assert exc_info.value.response.status_code == 404
    assert count == 1  # HTTPStatusError should not retry


# REQUEST ERROR
def test_request_exception(monkeypatch):
    def fake_get(*args, **kwargs):
        raise httpx.RequestError(message="Request error")

    monkeypatch.setattr(weather_client.httpx, "get", fake_get)
    with pytest.raises(httpx.RequestError):
        weather_client.get_weather(latitude=52.52, longitude=13.41)


# JSON DECODE ERROR
def test_json_decode_exception(monkeypatch):
    def fake_get(*args, **kwargs):
        return httpx.Response(
            status_code=200,
            # 直接设置文本响应正文,测试非法JSON或普通文本
            text="{invalid json",
            request=httpx.Request("GET",weather_client.WEATHER_URL)
        )

    monkeypatch.setattr(weather_client.httpx, "get", fake_get)
    with pytest.raises(JSONDecodeError):
        weather_client.get_weather(latitude=52.52, longitude=13.41)
