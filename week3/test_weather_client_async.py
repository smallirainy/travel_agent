
from json import JSONDecodeError

import httpx
import pytest
import weather_client_async


# 1. 正常返回
@pytest.mark.asyncio
async def test_get_weather_async_success():

    def mock_handler(request):
        return httpx.Response(
            status_code=200,
            json={
                "hourly": {
                    "temperature_2m": [20.5, 21.0]
                }
            },
            request=request
        )

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(transport=transport) as client:
        result = await weather_client_async.get_weather_async(
            52.52, 13.41, client
        )

    assert result == [20.5, 21.0]


# 2. 超时重试，最终失败
@pytest.mark.asyncio
async def test_timeout_async(monkeypatch):

    count = 0

    def mock_handler(_request):
        nonlocal count
        count += 1
        raise httpx.TimeoutException("TIMEOUT")

    async def mock_sleep(seconds):
        pass

    monkeypatch.setattr(
        weather_client_async.asyncio,
        "sleep",
        mock_sleep
    )

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(transport=transport) as client:
        with pytest.raises(httpx.TimeoutException):
            await weather_client_async.get_weather_async(
                52.52, 13.41, client
            )

    assert count == weather_client_async.MAX_ATTEMPTS


# 3. 超时重试后成功
@pytest.mark.asyncio
async def test_timeout_then_success(monkeypatch):

    count = 0

    def mock_handler(request):
        nonlocal count
        count += 1

        if count < 3:
            raise httpx.TimeoutException("TIMEOUT", request=request)

        return httpx.Response(
            status_code=200,
            json={
                "hourly": {
                    "temperature_2m": [20.5, 21.0]
                }
            },
            request=request
        )

    async def mock_sleep(seconds):
        pass

    monkeypatch.setattr(
        weather_client_async.asyncio,
        "sleep",
        mock_sleep
    )

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(transport=transport) as client:
        result = await weather_client_async.get_weather_async(
            52.52, 13.41, client
        )

    assert count == 3
    assert result == [20.5, 21.0]


# 4. 网络错误重试
@pytest.mark.asyncio
async def test_network_error_async(monkeypatch):

    count = 0

    def mock_handler(request):
        nonlocal count
        count += 1
        raise httpx.NetworkError("Network error", request=request)

    async def mock_sleep(seconds):
        pass

    monkeypatch.setattr(
        weather_client_async.asyncio,
        "sleep",
        mock_sleep
    )

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(transport=transport) as client:
        with pytest.raises(httpx.NetworkError):
            await weather_client_async.get_weather_async(
                52.52, 13.41, client
            )

    assert count == weather_client_async.MAX_ATTEMPTS


# 5. HTTP 状态码异常
@pytest.mark.asyncio
async def test_http_status_exception():

    count = 0

    def mock_handler(request):
        nonlocal count
        count += 1

        return httpx.Response(
            status_code=404,
            request=request
        )

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(transport=transport) as client:
        with pytest.raises(httpx.HTTPStatusError) as exc_info:
            await weather_client_async.get_weather_async(
                52.52, 13.41, client
            )

    assert exc_info.value.response.status_code == 404
    assert count == 1


# 6. RequestError
@pytest.mark.asyncio
async def test_request_exception():

    def mock_handler(request):
        raise httpx.RequestError(
            "Request error",
            request=request
        )

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(transport=transport) as client:
        with pytest.raises(httpx.RequestError):
            await weather_client_async.get_weather_async(
                52.52, 13.41, client
            )


# 7. JSONDecodeError
@pytest.mark.asyncio
async def test_json_decode_exception():

    def mock_handler(request):
        return httpx.Response(
            status_code=200,
            text="{invalid json",
            request=request
        )

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(transport=transport) as client:
        with pytest.raises(JSONDecodeError):
            await weather_client_async.get_weather_async(
                52.52, 13.41, client
            )
