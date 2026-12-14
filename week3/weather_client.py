import time
from json import JSONDecodeError
import httpx
from pydantic import Field, BaseModel
import logging



"""
横纬度，竖经度
"""

# API URL
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

# timeout_default
TIMEOUT_DEFAULT = 5
# max retry
MAX_RETRIES = 5

# 日志记录器
logger = logging.getLogger(__name__)

# 对应param字段封装
class ForecastRequest(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    hourly: str = Field(default="temperature_2m")
    forecast_days: int = Field(default=7, description="最大检测周期", ge=1, le=16)
    models: str = Field(default="cma_grapes_global")



def get_weather(latitude: float, longitude: float):
    request = ForecastRequest(latitude=latitude, longitude=longitude)
    # model_dump()用于直接把实例转为字典
    param = request.model_dump()


    for attempts in range(MAX_RETRIES):
        try:
            response = httpx.get(url=WEATHER_URL, params=param, timeout=TIMEOUT_DEFAULT)
            response.raise_for_status()
            data = response.json()
            return data["hourly"]["temperature_2m"]

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP状态码错误: {e.response.status_code}")
            raise
        # NetworkError,TimeoutException类似是RequestError的子类，所以要放在RequestError的前面执行，避免覆盖
        except httpx.NetworkError as e:
            if attempts == MAX_RETRIES-1:
                logger.error("网络错误，请检查")
                raise

            logger.warning(f"网络错误，重试中...,还有{MAX_RETRIES-attempts-1}次尝试")
            time.sleep(1)
            continue
        except httpx.TimeoutException as e:
            if attempts == MAX_RETRIES-1:
                logger.error("请求超时，重试次数已达上限")
                raise
            logger.warning(f"请求超时，重试中...({attempts+1}/{MAX_RETRIES})")
            time.sleep(1)
            continue

        except httpx.RequestError as e:
            logger.error("请求错误")
            raise
        except JSONDecodeError as e:
            logger.error("json解析错误")

            raise
