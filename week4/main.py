import logging

from openai import APIError
from pydantic import ValidationError

from week1.config import api_key, api_base_url
from week4.llm_client import LLMClient
from week4.travel_planner import TravelPlanner


def main():

    logging.basicConfig(
        level=logging.INFO
    )

    llm = LLMClient(
        api_key=api_key,
        base_url=api_base_url,
        model="deepseek-flash"
    )

    planner = TravelPlanner(llm)

    while True:

        user_input = input("请输入旅行需求：").strip()

        if user_input.lower() == "exit":
            break

        try:
            plan = planner.generate_plan(user_input)

            print(plan.model_dump_json(indent=2))

        except ValidationError as e:
            print("旅行计划数据校验失败：", e)

        except APIError:
            print("模型调用失败，请稍后重试")

        except ValueError as e:
            print("处理失败：", e)


if __name__ == "__main__":
    main()