import pydantic
import pytest
from pydantic import ValidationError

from week5.tool_models import BudgetArgs


def test_valid_budget_args():
    raw = '{"days":7,"daily_cost":1500}'

    args = BudgetArgs.model_validate_json(raw)
    assert args.days == 7
    assert args.daily_cost == 1500

def test_invalid_budget_args():
    raw = '{"days":-7,"daily_cost":1500}'

    with pytest.raises(ValidationError) as exc_info:
        BudgetArgs.model_validate_json(raw)

    errors = exc_info.value.errors()

    assert errors[0]["loc"] == ("days",)
    assert errors[0]["type"] == "greater_than_equal"

def test_missing_budget_args():
    raw = '{"days":7}'

    with pytest.raises(ValidationError) as exc_info:
        BudgetArgs.model_validate_json(raw)

    errors = exc_info.value.errors()

    assert errors[0]["loc"] == ("daily_cost",)
    assert errors[0]["type"] == "missing"

