import json

from pydantic import field_validator

from pydantic import BaseModel,Field,ConfigDict
# 给每个字段添加 description。在 Agent 项目中，它不只是代码说明，也会成为提供给模型的参数描述。
class BudgetArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    days: int = Field(
        ge=1,
        description="计划旅行的总天数，单位为天"
    )

    daily_cost: float = Field(
        ge=0,
        description="每天预计花费的金额，单位为人民币元"
    )

schema = BudgetArgs.model_json_schema()
print(type(schema))
print(json.dumps(schema,indent=2,ensure_ascii=False))
# dump函数用于解析python对象转为json字符串后写入文件，json.dumps()用于返回json字符串

class GeocodeArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    city: str = Field(min_length=1,description="城市名称")

    @field_validator("city")
    @classmethod
    def validate_city(cls, v):
        if not v or not v.strip():
            raise ValueError("城市名称不能为空")
        return v.strip()


class WeatherArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    latitude: float = Field(ge=-90,le=90,description="纬度")
    longitude: float = Field(ge=-180,le=180,description="经度")
    forecast_days: int = Field(ge=1,le=16,default=7,description="预测天数")
