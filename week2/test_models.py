import pytest
from pydantic import ValidationError
from models import Budget, Place, RoutePlan, TravelRequest


def test_budget_valid():
    budget = Budget(amount=2000, currency="CNY")
    assert budget.amount == 2000
    assert budget.currency == "CNY"


def test_budget_amount_must_be_positive():
    with pytest.raises(ValidationError):
        Budget(amount=-100, currency="CNY")


def test_budget_currency_invalid():
    with pytest.raises(ValidationError):
        Budget(amount=1000, currency="EUR")


def test_place_valid():
    place = Place(name="洪崖洞", city="重庆")
    assert place.name == "洪崖洞"
    assert place.country == "China"


def test_place_name_missing():
    with pytest.raises(ValidationError):
        Place(city="重庆")


def test_route_plan_valid():
    start = Place(name="解放碑", city="重庆")
    end = Place(name="洪崖洞", city="重庆")

    route = RoutePlan(
        start_place=start,
        end_place=end,
        transport="walking",
        estimated_minutes=15
    )

    assert route.estimated_minutes == 15


def test_route_plan_minutes_invalid():
    start = Place(name="解放碑", city="重庆")
    end = Place(name="洪崖洞", city="重庆")

    with pytest.raises(ValidationError):
        RoutePlan(
            start_place=start,
            end_place=end,
            transport="walking",
            estimated_minutes=0
        )


def test_travel_request_valid():
    request = TravelRequest(
        destination="重庆",
        days=3,
        interests=["火锅", "夜景", "老街"],
        budget={"amount": 2000, "currency": "CNY"},
        companions=1
    )

    assert request.destination == "重庆"
    assert request.budget.amount == 2000


def test_travel_request_missing_destination():
    with pytest.raises(ValidationError):
        TravelRequest(
            days=3,
            interests=["火锅"],
            budget={"amount": 2000, "currency": "CNY"}
        )


def test_travel_request_empty_interests():
    with pytest.raises(ValidationError):
        TravelRequest(
            destination="重庆",
            days=3,
            interests=["   "],
            budget={"amount": 2000, "currency": "CNY"}
        )