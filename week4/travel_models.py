
from pydantic import BaseModel, Field


class Place(BaseModel):
    name: str = Field(min_length=1)
    city: str = Field(min_length=1)


class TravelPlan(BaseModel):
    destination: str = Field(min_length=1)
    days: int = Field(ge=1, le=30)
    budget: float = Field(gt=0)
    places: list[Place] = Field(min_length=1)
