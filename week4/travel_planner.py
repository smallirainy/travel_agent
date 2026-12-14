from week4.llm_client import LLMClient
from week4.prompts import build_travel_json_prompt
from week4.travel_models import TravelPlan

class TravelPlanner:
    def __init__(self,llm:LLMClient):
        self.llm = llm

    def generate_plan(self, user_input:str)->TravelPlan:
# 1. 校验用户输入
        if not user_input or not user_input.strip():
            raise ValueError("输入不能为空")
# 2. 构造 messages
        prompt = build_travel_json_prompt(user_input)
        messages = [
            {
                "role": "system",
                "content": "你是一名专业的旅行规划助手。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
# 3. 调用 LLMClient
        raw = self.llm.chat(messages=messages, json_mode=True)
# 4. 使用 Pydantic 解析 JSON
        travel_plan = TravelPlan.model_validate_json(raw)


# 5. 返回 TravelPlan 实例
        return travel_plan
