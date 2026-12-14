import logging
import time
from openai import OpenAI, APITimeoutError, APIConnectionError
from openai.types.chat import ChatCompletionMessageParam
from openai import APIError

logger = logging.getLogger(__name__)



class LLMClient:
    # 初始化函数
    def __init__(
        self,
        api_key: str,
        base_url: str,
        model: str
    ):
        self.model = model

        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=30.0,
            max_retries=2
        )


    def chat(
            self,
            messages:list[ChatCompletionMessageParam],
            temperature:float = 0.7,
            json_mode=False
    )->str:
        if json_mode:
            response_format = {"type":"json_object"}
        else:
            response_format = {"type":"text"}
        start = time.perf_counter()
        logger.info("开始调用模型:%s", self.model)
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                stream=False,
                response_format=response_format

            )

            elasped = time.perf_counter() - start
            logger.info("模型调用完成，耗时:%s", elasped)
            if response.usage is not None:
                logger.info(
                    "输入Token: %s, 输出Token: %s, 总Token: %s",
                    response.usage.prompt_tokens,
                    response.usage.completion_tokens,
                    response.usage.total_tokens
                )
            # 检查返回选项
            if not response.choices:
                logger.error("模型未返回任何选项")
                raise ValueError("模型返回选项为空")

            # 获取并校验模型回答
            content = response.choices[0].message.content

            if not content or not content.strip():
                logger.error("模型返回内容为空")
                raise ValueError("模型返回为空")
            return content

        except APITimeoutError as e:
            logger.error("模型调用超时: %s", e)
            raise
        except APIConnectionError as e:
            logger.error("模型连接错误: %s", e)
            raise
        except APIError as e:
            logger.error("其他API错误: %s", e)
            raise