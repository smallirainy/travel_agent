import asyncio
import logging
import time
from json import JSONDecodeError

from openai import APITimeoutError,APIConnectionError
import httpx
from pydantic import Field, BaseModel

# API URL
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

# timeout_default
TIMEOUT_DEFAULT = 7
# max retry
MAX_ATTEMPTS = 5

# 日志记录器
logger = logging.getLogger(__name__)


# 对应param字段封装
class ForecastRequest(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    hourly: str = Field(default="temperature_2m")
    forecast_days: int = Field(default=7, description="最大检测周期", ge=1, le=16)
    models: str = Field(default="cma_grapes_global")


async def get_weather_async(latitude: float, longitude: float,client:httpx.AsyncClient):
    request = ForecastRequest(latitude=latitude, longitude=longitude)
    # model_dump()用于直接把实例转为字典
    params = request.model_dump()

    for attempts in range(MAX_ATTEMPTS):
        try:
            response = await client.get(
                WEATHER_URL,
                params=params,
                timeout=TIMEOUT_DEFAULT
            )

            response.raise_for_status()
            return response.json()["hourly"]["temperature_2m"]
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP状态码错误: {e.response.status_code}")
            raise
        # NetworkError,TimeoutException类似是RequestError的子类，所以要放在RequestError的前面执行，避免覆盖
        except httpx.NetworkError as e:
            if attempts == MAX_ATTEMPTS - 1:
                logger.error("网络错误，请检查")
                raise

            logger.warning(f"网络错误，重试中...,还有{MAX_ATTEMPTS - attempts - 1}次尝试")
            await asyncio.sleep(1)
            continue
        except httpx.TimeoutException as e:
            if attempts == MAX_ATTEMPTS - 1:
                logger.error("请求超时，重试次数已达上限")
                raise
            logger.warning(f"请求超时，重试中...({attempts + 1}/{MAX_ATTEMPTS})")
            await asyncio.sleep(1)
            continue

        except httpx.RequestError as e:
            logger.error("请求错误")
            raise
        except JSONDecodeError as e:
            logger.error("json解析错误")

            raise


async def main():
    async with httpx.AsyncClient() as client:

        # 1. 顺序执行
        start = time.perf_counter()

        await get_weather_async(52.52, 13.41, client)
        await get_weather_async(52.52, 13.45, client)
        await get_weather_async(52.52, 13.46, client)

        sequential_time = time.perf_counter() - start

        # 2. 并发执行
        start = time.perf_counter()

        await asyncio.gather(
            get_weather_async(52.52, 13.41, client),
            get_weather_async(52.52, 13.45, client),
            get_weather_async(52.52, 13.46, client)
        )

        concurrent_time = time.perf_counter() - start

        print(f"顺序执行：{sequential_time:.2f} 秒")
        print(f"并发执行：{concurrent_time:.2f} 秒")


if __name__ == "__main__":
    asyncio.run(main())
