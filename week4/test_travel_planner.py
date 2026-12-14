import httpx
import pytest
from openai import APITimeoutError
from pydantic import ValidationError

from week4.llm_client import LLMClient
from week4.travel_models import TravelPlan
from week4.travel_planner import TravelPlanner


def test_generate_plan_success(monkeypatch):

    llm = LLMClient(
        api_key="fake_api_key",
        base_url="https://example.com/v1",
        model="fake_model"
    )
    def fake_chat(*args,**kwargs):
        return """
        {
            "destination":"重庆",
            "days":7,
            "budget":2000,
            "places":[
                {
                    "name":"解放碑",
                    "city":"重庆"
                }
            ]


        }
        """
    monkeypatch.setattr(llm,"chat",fake_chat)

    planner = TravelPlanner(llm)

    result = planner.generate_plan("我想去重庆旅游7天，预算2000元，想去解放碑。")
    assert isinstance(result,TravelPlan)
    assert result.destination == "重庆"

def test_empty_input(monkeypatch):

    llm = LLMClient(
        api_key="fake_api_key",
        base_url="https://example.com/v1",
        model="fake_model"
    )

    def fake_chat(*args, **kwargs):
        pytest.fail("空白输入不应该触发模型调用")

    monkeypatch.setattr(llm, "chat", fake_chat)

    planner = TravelPlanner(llm)

    with pytest.raises(ValueError, match="输入不能为空"):
        planner.generate_plan("   ")

def test_invalid_json(monkeypatch):
    llm = LLMClient(
        api_key="fake_api_key",
        base_url="https://example.com/v1",
        model="fake_model"
    )

    def fake_chat(*args,**kwargs):
        return """
        {
            "destination":"重庆",
            budget:2000,
            "days":7,
            "places":[
                {
                     "name":"解放碑",
                    "city":"重庆"
                }
            ]
        }
        """
    monkeypatch.setattr(llm,"chat",fake_chat)
    planner = TravelPlanner(llm)
    with pytest.raises(ValidationError) as exc_info:
        planner.generate_plan("我想去重庆旅游7天，预算2000元，想去解放碑。")

    errors = exc_info.value.errors()
    assert errors[0]["loc"] == ()
    assert errors[0]["type"] == "json_invalid"

def test_invalid_plan(monkeypatch):
    llm = LLMClient(
        api_key="fake_api_key",
        base_url="https://example.com/v1",
        model="fake_model"
    )

    def fake_chat(*args, **kwargs):
        return """
            {
                "destination":"重庆",
                "budget":-2000,
                "days":7,
                "places":[
                    {
                         "name":"解放碑",
                        "city":"重庆"
                    }
                ]
            }
            """

    monkeypatch.setattr(llm, "chat", fake_chat)
    planner = TravelPlanner(llm)

    with pytest.raises(ValidationError) as exc_info:
        planner.generate_plan("我想去重庆旅游7天，预算2000元，想去解放碑。")
    errors = exc_info.value.errors()
    print(errors)
    assert errors[0]["loc"] == ("budget",)
    assert errors[0]["type"] == "greater_than"

def test_api_error(monkeypatch):

    llm = LLMClient(
        api_key="fake_api_key",
        base_url="https://example.com/v1",
        model="fake_model"
    )

    def fake_chat(*args, **kwargs):
        raise APITimeoutError(
            request=httpx.Request(
                "POST",
                "https://example.com/v1/chat/completions"
            )
        )

    monkeypatch.setattr(llm, "chat", fake_chat)

    planner = TravelPlanner(llm)

    with pytest.raises(APITimeoutError):
        planner.generate_plan(
            "我想去重庆旅游7天，预算2000元，想去解放碑。"
        )
