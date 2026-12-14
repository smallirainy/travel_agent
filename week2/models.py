from typing import Optional,List

from pydantic import BaseModel,Field,field_validator
# define 4 dataClasses
# 1.travelRequests
class TravelRequest(BaseModel):
    destination:str = Field(min_length=1,description="目的地")
    days:int = Field(gt=0,le=30,description="停留天数")
    interests:List[str] = Field(min_length=1,description="兴趣列表")
    budget:Budget
    companions:Optional[int] = Field(default=1,ge=1,description="同行人数,最少为0")

    @field_validator("interests")
    @classmethod
    def validate_interests(cls,value:List[str])->List[str]:
        cleaned = [item.strip() for item in value if item.strip()]
        if not cleaned:
            raise ValueError("兴趣列表不能为空")
        return cleaned

# 2.place
class Place(BaseModel):
    name:str = Field(min_length=1,description="地点名称")
    city:str = Field(min_length=1,description="城市")
    country:str = Field(default="China",min_length=1,description="国家")


# 3.routePlan
class RoutePlan(BaseModel):
    start_place:Place
    end_place:Place
    transport:str = Field(min_length=1,description="交通工具，例如:电车，飞机")
    estimated_minutes:int = Field(gt=0,description="预计消耗时间")


# 4.budget
class Budget(BaseModel):
    amount:float = Field(gt=0,description="金额必须大于0")
    currency:str = Field(default="CNY",description="货币种类，默认CNY，支持CNY,JPY,USD")

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value:str)->str:
        allowed={"CNY","JPY","USD"}
        if value not in allowed:
            raise ValueError("只接收CNY,JPY,USD")
        return value