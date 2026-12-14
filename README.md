# Travel Agent · 旅行规划助手

在命令行输入一句旅行需求，程序会调用大语言模型，并用 Pydantic 校验返回的 JSON。通过校验后，终端会显示目的地、天数、预算和地点列表。

**第一个月进度**　已实现从自然语言输入到结构化旅行计划的完整流程。天气客户端可以独立运行，目前规划器还不会主动查询天气或调用其他工具。

## 输入与输出

在终端输入 `我想去重庆玩三天，预算 1500 元，想看洪崖洞和解放碑。`，可能得到如下结果。这里使用手写示例演示字段格式，实际内容取决于模型。

```json
{
  "destination": "重庆",
  "days": 3,
  "budget": 1500,
  "places": [
    { "name": "洪崖洞", "city": "重庆" },
    { "name": "解放碑", "city": "重庆" }
  ]
}
```

计划天数限 1 至 30 天，预算必须大于 0，地点列表至少包含一项。程序会检查格式和字段约束，价格、开放时间和路线仍需自行核实。

## 快速开始

以下命令在仓库根目录运行。本月使用 Python 3.14.3 完成测试。第 2 周的模型使用了 Python 3.14 的延迟注解求值。

```bash
git clone https://github.com/smallirainy/travel_agent.git
cd travel_agent
python -m venv .venv
```

在 Windows PowerShell 中执行 `.\.venv\Scripts\Activate.ps1`，在 macOS 或 Linux 中执行 `source .venv/bin/activate`。激活虚拟环境后安装依赖并运行离线测试。

```bash
python -m pip install -r requirements.txt
python -m pytest -q week2 week3 week4
```

测试使用模拟响应，无需配置真实密钥。首月共通过 40 项测试，覆盖旅行数据模型 10 项、天气客户端 14 项和旅行规划 16 项。

### 运行旅行规划器

1. 将 [`.env.example`](.env.example) 复制为仓库根目录下的 `.env`。如果已有配置，请保留原文件。
2. 将 `API_BASE_URL` 设为兼容 OpenAI Chat Completions 的服务地址，将 `API_KEY` 设为该服务的密钥。只在本地填写，勿将密钥写入示例文件。
3. [入口程序](week4/main.py) 默认使用 `deepseek-flash`。请确认服务支持该模型和 JSON 输出。如果使用其他模型，需修改入口中的 `model` 参数。

```bash
python -m week1.main
python -m week4.main
```

第一条命令检查配置是否加载，第二条启动交互。输入 `exit` 退出。提交旅行需求会把输入发送给配置的模型服务，可能产生费用，请避免输入个人敏感信息。

## 代码与学习记录

| 周次 | 主要成果 | 阅读入口 |
| --- | --- | --- |
| 第 1 周 | 用 python-dotenv 加载配置，拆分模块 | [配置](week1/config.py) · [笔记](week1/week1_env_and_modules.md) |
| 第 2 周 | 用 Pydantic 定义旅行需求、预算、地点和路线 | [模型](week2/models.py) · [测试](week2/test_models.py) |
| 第 3 周 | 用 HTTPX 实现同步与异步天气查询，处理超时、重试和异常 | [同步](week3/weather_client.py) · [异步](week3/weather_client_async.py) · [笔记与流程图](week3/week3.md) |
| 第 4 周 | 封装模型客户端，编排旅行规划流程，验证结构化结果 | [规划器](week4/travel_planner.py) · [学习总结](week4/Week4学习总结.md) |

[命令行入口](week4/main.py) 复用第 1 周的配置，创建 [LLMClient](week4/llm_client.py) 并传给规划器。规划器检查输入，用 [提示词](week4/prompts.py) 组织请求，再通过 [TravelPlan](week4/travel_models.py) 校验模型输出。第 2 周的领域模型和第 3 周的天气客户端目前独立于这条流程。

## 下一步

计划将天气查询封装为可调用的工具，为模型增加工具选择、参数校验、结果回传和循环停止条件，并补充相应的自动化测试。
