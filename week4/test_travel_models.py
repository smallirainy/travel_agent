import pytest
from pydantic import ValidationError

from week4.travel_models import TravelPlan


def test_valid_plan():
    raw = """
    {
        "destination": "重庆",
        "days": 3,
        "budget": 1500,
        "places": [
            {"name": "洪崖洞", "city": "重庆"}
        ]
    }
    """

    plan = TravelPlan.model_validate_json(raw)

    assert plan.destination == "重庆"
    assert plan.days == 3
    assert plan.budget == 1500
    assert plan.places[0].name == "洪崖洞"
    assert plan.places[0].city == "重庆"
    assert len(plan.places) == 1

def test_invalid_days():
    raw = """
    {
        "destination": "重庆",
        "days": -1,
        "budget": 1500,
        "places": [
            {"name": "洪崖洞", "city": "重庆"}
        ]
    }
    """

    with pytest.raises(ValidationError) as exc_info:
        TravelPlan.model_validate_json(raw)
    errors = exc_info.value.errors()
    assert errors[0]["loc"] == ("days",)
    assert errors[0]["type"] == "greater_than_equal"

def test_missing_nested_field():
    raw = """
    {
        "destination": "重庆",
        "days": 3,
        "budget": 1500,
        "places": [
            {"name": "洪崖洞"}
        ]
    }
    """

    with pytest.raises(ValidationError) as exc_info:
        TravelPlan.model_validate_json(raw)
    errors= exc_info.value.errors()
    assert errors[0]["loc"] == ("places",0,"city")
    assert errors[0]["type"] == "missing"
def test_invalid_json():
    raw = """
    {
        destination: "重庆",
        "days": 3,
        "budget": 1500,
        "places": [
            {"name": "洪崖洞", "city": "重庆"}
        ]
    }
    """
    with pytest.raises(ValidationError) as exc_info:
        TravelPlan.model_validate_json(raw)
    errors = exc_info.value.errors()
    assert errors[0]["loc"] == ()
    assert errors[0]["type"] == "json_invalid"
def test_invalid_budget():
    raw = """
    {
        "destination": "重庆",
        "days": 3,
        "budget": -1500,
        "places": [
            {"name": "洪崖洞", "city": "重庆"}
        ]
    }
    """
    with pytest.raises(ValidationError) as exc_info:
        TravelPlan.model_validate_json(raw)
    errors = exc_info.value.errors()
    assert errors[0]["loc"] == ("budget",)
    assert errors[0]["type"] == "greater_than"
