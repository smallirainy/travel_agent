# Agent Learning · Week 4 学习总结

> 本周把模型调用、结构化输出和数据校验整合进一个可以独立测试的命令行旅行规划器。

## 1. 本周学习路线与成果

| 阶段 | 核心内容 | 主要产出 |
|---|---|---|
| DAY1 | OpenAI SDK、模型调用、消息结构、Token | 基础 API 调用（本地练习） |
| DAY2 | 会话上下文、历史消息、JSON 持久化 | save_session、load_sessions（本地练习） |
| DAY3–4 | Prompt Engineering、分类、总结、信息提取 | prompts.py |
| DAY5 | JSON Output、Pydantic、数据约束 | travel_models.py、5 项测试 |
| DAY6 | 客户端封装、异常、超时重试、日志、Mock | llm_client.py、6 项测试 |
| DAY7 | 依赖注入、业务编排、CLI、分层测试 | travel_planner.py、main.py、业务层测试练习 |

DAY1–4 的细分依据已有学习记录归纳，不代表逐日原始计划的完整复刻。

## 2. DAY1–2：SDK 调用与会话管理

### 2.1 SDK 与 HTTP API

- API 是服务提供的调用接口；HTTP 是常见的通信协议；SDK 是帮助开发者调用 API 的工具库。
- OpenAI SDK 封装了请求构造、响应解析、异常处理等操作，底层仍然需要发起网络请求。
- 兼容 OpenAI 接口的第三方服务可以通过 `base_url`、`api_key` 和 `model` 配置调用，但具体能力取决于服务端兼容性。
- API Key 应通过环境变量读取，不应硬编码或提交到 Git。

```python
response = client.chat.completions.create(
    model="deepseek-flash",
    messages=[{"role": "user", "content": "你好"}],
    stream=False,
)
content = response.choices[0].message.content
```

`choices` 是候选回答列表，即使默认只返回一个候选，也需要通过索引访问；`message` 是消息对象，`content` 是回答正文。生产代码应考虑空列表和空内容。

### 2.2 role 与 name

| role | 含义 |
|---|---|
| system | 提供角色设定、任务规则和行为约束 |
| user | 用户提出的问题或需求 |
| assistant | 模型先前产生的回答，也可由调用方构造作为示例或上下文 |

`assistant` 消息不意味着模型会自动先向用户发送该内容；它只是传给模型的上下文之一。`name` 是可选的参与者名称，用于辅助区分消息来源，并非替代 `role`。具体支持情况取决于接口。

### 2.3 会话上下文与持久化

本周使用的 Chat Completions 调用不会自动继承本地上一次请求的消息列表。多轮会话需要维护历史：

```python
messages.append({"role": "user", "content": user_input})
answer = llm.chat(messages)
messages.append({"role": "assistant", "content": answer})
```

通过 `save_session`、`load_sessions` 保存和恢复 JSON 历史；初始化时复制系统消息，避免意外修改共享字典。长期会话还需关注上下文长度、Token 成本与隐私。

### 2.4 Token 与响应元数据

- `prompt_tokens`：输入 Token 数量。
- `completion_tokens`：输出 Token 数量。
- `total_tokens`：总 Token 数量。
- `finish_reason`：生成结束原因，例如正常停止或达到长度限制。
- Token 并不等于汉字数或单词数；不同模型的计量方式可能不同。

参考：[OpenAI Python SDK](https://github.com/openai/openai-python)、[DeepSeek API 文档](https://api-docs.deepseek.com/zh-cn/)。

## 3. DAY3–4：Prompt Engineering

### 3.1 本周实践

在 `prompts.py` 中构造旅行规划、分类、总结、信息提取及 JSON 输出等任务指令。一个易维护的 Prompt 通常明确角色、任务、输入、限制、输出格式和必要示例。

| 方法 | 核心含义 |
|---|---|
| Zero-shot | 直接给任务，不提供示例 |
| Few-shot | 提供少量输入输出示例，帮助模型理解任务格式 |
| CoT | 引导模型进行多步推理；应用中可要求简明推理依据或中间结果 |
| Auto-CoT | 自动构建用于多步推理的示例，而非逐条手写 |
| Self-consistency | 对同一问题采样多个推理结果，依据一致性选择答案；不保证正确 |
| Generated Knowledge Prompting | 先生成相关知识，再用这些知识辅助回答；生成知识仍需验证 |
| Prompt chaining | 将复杂任务拆分成多个顺序执行的模型调用 |
| A/B 对比 | 固定输入和评价标准，比较不同 Prompt 的表现 |

### 3.2 工程意义

Prompt 构造与 API 调用分离，使提示词可以独立修改、复用和评估。Prompt 约束属于模型指令，不是强制业务校验；模型可能忽略规则或擅自修正需求。

## 4. DAY5：结构化输出与 Pydantic

### 4.1 JSON Mode 与数据校验的区别

```python
response_format={"type": "json_object"}
```

JSON Mode 主要约束模型输出 JSON 格式，不保证字段完整、类型正确或业务合理；仍需明确提示模型输出 JSON，并处理截断、空内容等情况。

```python
plan = TravelPlan.model_validate_json(raw)
```

Pydantic 负责解析 JSON 字符串、转换类型、验证字段及嵌套模型约束，并返回模型实例。

| 方法 | 用途 |
|---|---|
| model_validate_json(raw) | 从 JSON 字符串等支持的 JSON 输入解析并校验 |
| model_validate(data) | 校验 Python 对象，如字典 |
| model_dump() | 将模型实例转换为字典 |
| model_dump_json() | 将模型实例序列化为 JSON 字符串 |

### 4.2 数据结构与测试

本周的 TravelPlan 包含 `destination`、`days`、`budget`、`places`，其中 places 是嵌套地点对象的列表。通过 `Field` 等约束限制天数、预算等字段。

5 项已确认通过的测试：正常计划、非法天数、缺少嵌套字段、非法 JSON、非法预算。

### 4.3 问答衍生知识

- JSON 字符串和 Python 字典不是同一种类型；`json.loads(raw)` 可以将 JSON 字符串解析为 Python 对象。
- Pydantic 默认可能将 `"2000"` 转换为数值；测试非法字段应选择确定违反实际约束的数据，例如负数预算（若要求非负或正数）。
- `ValidationError` 是 `ValueError` 的子类；捕获时应先捕获更具体的异常。
- `exc_info.value.errors()` 返回结构化错误列表；`loc` 表示错误位置，`type` 表示错误类别。
- `("budget",)` 是单元素元组，逗号是关键；`("budget")` 只是字符串。
- `len(plan.places) == 1` 验证列表元素数量，不是验证整个计划只有一个字段。

| Pydantic 错误类型 | 常见含义 |
|---|---|
| json_invalid | JSON 语法错误 |
| missing | 缺少必填字段 |
| greater_than | 未满足 gt 约束 |
| greater_than_equal | 未满足 ge 约束 |
| float_parsing | 无法转换为浮点数 |
| value_error | 自定义校验等引发的 ValueError |

真实联调中发现：模型可能将负数天数、负数预算自动改成合法数值。因此 Pydantic 校验通过并不证明原始用户需求被忠实保留。要可靠测试非法输出，应通过 Mock 固定模型返回值；未来还需要独立的需求校验与语义一致性检查。

参考：[Pydantic Models](https://docs.pydantic.dev/latest/concepts/models/)、[DeepSeek JSON Output](https://api-docs.deepseek.com/zh-cn/guides/json_mode/)。

## 5. DAY6：LLMClient 工程化封装

### 5.1 模块职责

LLMClient 负责通用模型调用、超时重试配置、日志记录、基础返回值检查和异常传递，不依赖具体旅行规划模型。

```python
client = OpenAI(api_key=api_key, base_url=base_url,
                timeout=30.0, max_retries=2)
```

- `max_retries=2` 表示首次请求之外最多再重试两次（仅适用于可重试情况）。
- 超时配置并不等于包含重试在内的整个调用的总时限。
- 不应无目的叠加 SDK 重试与手写重试循环。
- `with_options(timeout=5.0)` 可为特定调用覆盖客户端配置；更细粒度的 timeout 可区分连接、读取、写入和连接池等待。

### 5.2 自定义 json_mode

```python
def chat(self, messages, temperature=0.7, json_mode: bool = False) -> str:
    response_format = {"type": "json_object"} if json_mode else {"type": "text"}
    # 将 response_format 传给 SDK 的 create 方法
```

`json_mode` 是我们自己定义的业务友好参数，不是 SDK 原生参数；原生参数为 `response_format`。它属于 `chat()` 方法，而非构造函数。无论是否启用 JSON Mode，当前 `chat()` 的返回类型仍为字符串。

### 5.3 异常处理

| 异常 | 含义 |
|---|---|
| APITimeoutError | 请求超时 |
| APIConnectionError | 网络连接失败 |
| AuthenticationError | 认证失败（通常 401） |
| BadRequestError | 请求不合法（通常 400） |
| RateLimitError | 限流（通常 429） |
| InternalServerError | 服务端错误 |
| APIError | SDK API 异常的通用基类之一 |

捕获顺序：`APITimeoutError` → `APIConnectionError` → `APIError`。具体子类必须放在父类之前。记录日志后使用裸 `raise` 重新抛出原异常；如果遗漏 `raise`，函数可能隐式返回 `None`，违反返回类型契约。

### 5.4 日志与变量作用域

```python
logger = logging.getLogger(__name__)
# 以下逻辑应位于 chat() 内部
start = time.perf_counter()
# ... 发起请求，得到 response ...
elapsed = time.perf_counter() - start
logger.info("模型调用完成，耗时: %.2f 秒", elapsed)
```

- logger 为模块级变量，方法内部可读取；start、response、elapsed 为单次调用的局部变量。
- 类体中的语句在定义类时执行，不会等待方法调用；不能在类体中直接访问方法内的局部变量。
- `self.model`、`self.client` 为实例属性；没有必要把每次调用的 response 保存为实例属性。
- `%.2f` 表示保留两位小数；`elapsed` 是正确拼写。
- `logging.basicConfig()` 应由程序入口统一配置；默认 INFO 日志可能不显示。
- 记录 Token 前判断 `response.usage is not None`；避免日志泄露密钥和敏感内容。
- 当前成功请求耗时包含 SDK 内部重试时间；失败请求耗时统计可作为后续优化。

### 5.5 输出检查

先判断 `response.choices` 是否为空，再访问 `choices[0].message.content`；使用 `if not content or not content.strip()` 拒绝 None、空字符串、纯空白字符串。

参考：[SDK 异常、重试和超时](https://github.com/openai/openai-python)、[Python logging](https://docs.python.org/zh-cn/3/howto/logging.html)。

## 6. DAY7：业务层、依赖注入与 CLI

### 6.1 分层架构

```mermaid
flowchart TD
    A[main.py 用户交互层] --> B[TravelPlanner 业务层]
    B --> C[prompts.py 构造指令]
    B --> D[LLMClient 模型调用层]
    B --> E[TravelPlan 数据模型]
    D --> F[SDK 与外部 API]
```

| 模块 | 职责 |
|---|---|
| main.py | 接收输入、展示输出、处理面向用户的异常 |
| travel_planner.py | 校验用户输入，协调 Prompt、模型调用与解析 |
| prompts.py | 构造模型指令 |
| llm_client.py | 通用模型调用与基础工程保障 |
| travel_models.py | 数据结构和字段校验 |

单一职责原则：一个模块应围绕明确的职责组织，而不是将所有功能堆在一个类中。分层架构让不同层可以独立演进和测试。

### 6.2 依赖注入（Dependency Injection）

```python
class TravelPlanner:
    def __init__(self, llm: LLMClient):
        self.llm = llm
```

由外部创建客户端并传入业务类，而不是让业务类自行读取密钥和创建客户端。这样便于替换依赖、Mock 和复用；未来 FastAPI、Spring 等框架也会使用依赖注入思想。

### 6.3 业务函数的输入输出契约

```python
def generate_plan(self, user_input: str) -> TravelPlan:
    if not user_input or not user_input.strip():
        raise ValueError("输入不能为空")
    messages = build_travel_json_prompt(user_input)
    raw = self.llm.chat(messages=messages, json_mode=True)
    return TravelPlan.model_validate_json(raw)
```

此例假设 Prompt 构造函数返回 messages 列表；若返回字符串，需先包装为 role/content 消息列表。方法名沿用最新测试中的 `generate_plan`，实际项目需统一命名。

业务层不应直接执行 `input()`，否则 CLI、HTTP 接口和 Agent 工具无法自然复用。模型空内容检查已由 LLMClient 负责，不必机械重复。不要无意间把 Pydantic 的 ValidationError 转换成普通 ValueError，否则上层难以区分异常来源。

### 6.4 CLI 与程序入口

```python
if __name__ == "__main__":
    main()
```

直接执行文件或使用 `python -m week4.main` 时进入 main；作为模块导入时不会自动调用 main。CLI 使用循环接收需求，处理异常后可继续输入，支持 exit 退出。此处连续输入是独立任务，不等于多轮会话。

参考：[Python __main__](https://docs.python.org/zh-cn/3/library/__main__.html)、[Dependency Injection](https://martinfowler.com/articles/injection.html)。

## 7. 本周重点衍生知识：软件测试分层

### 7.1 单元测试、集成测试、E2E

| 测试类型 | 验证对象 | 本项目示例 |
|---|---|---|
| Unit Testing（单元测试） | 某个模块或行为是否正确 | TravelPlan、LLMClient、TravelPlanner 的独立测试 |
| Integration Testing（集成测试） | 多个真实组件的接口与协作是否正确 | 将真实客户端、Prompt、数据模型组合起来验证 |
| E2E（End-to-End，端到端测试） | 从用户入口到最终输出的完整路径 | 通过 CLI 提交需求、检查输出和退出行为 |

测试金字塔通常建议较多快速单元测试、适量集成测试、较少成本较高的 E2E 测试。这是经验原则，不是固定比例。E2E 也可以使用受控外部服务；是否访问真实网络不是区分测试类型的唯一标准。手动真实 API 联调属于验证活动，不等于已经编写了自动化 E2E 测试。

### 7.2 为什么下级模块测试通过，还要测试业务层？

下级模块正确，不代表业务层正确地使用了它们。例如：业务层可能忘记传入 `json_mode=True`、忘记解析 JSON、在空输入时仍调用模型、吞掉异常或返回错误类型。

| 层级 | 被测对象 | Mock 边界 | 重点 |
|---|---|---|---|
| DAY5 | TravelPlan | 无 | 数据是否合法 |
| DAY6 | LLMClient.chat() | SDK 的 create() | 参数传递、返回值检查、异常传播 |
| DAY7 | TravelPlanner.generate_plan() | LLMClient.chat() | 业务编排、调用顺序、校验和异常传播 |

DAY7 保留真实 Prompt 和 Pydantic，隔离网络相关依赖；单元测试边界并非绝对固定。业务层测试不是重新穷举 Pydantic 的所有字段约束，而是验证是否正确使用校验模块。

### 7.3 Mock 与 monkeypatch 的定位

```python
# DAY6：模拟 SDK 返回对象
monkeypatch.setattr(llm.client.chat.completions, "create", fake_create)
# DAY7：模拟客户端返回字符串
monkeypatch.setattr(llm, "chat", fake_chat)
```

`monkeypatch.setattr(obj, name, value)` 替换指定对象上的属性；应定位实际调用的位置。定义 fake 函数不会执行它，只有调用被替换方法时才会执行。pytest 会在测试结束后撤销 monkeypatch 的修改。

Mock 掉 create 后并未执行 SDK 内部重试逻辑，因此不能声称这些测试验证了 SDK 重试次数。

### 7.4 SimpleNamespace 与字典

```python
from types import SimpleNamespace
message = SimpleNamespace(content="你好")
message.content
# 对比：字典使用 message["content"]
```

SimpleNamespace 快速创建拥有属性的对象，适合模拟 SDK 的属性访问结构。

```python
fake_response = SimpleNamespace(
    choices=[SimpleNamespace(message=SimpleNamespace(content="你好"))],
    usage=None,
)
```

`usage=None` 表示属性存在但没有统计信息；省略该属性会在访问时触发 AttributeError。若测试 Token 日志，可以构造包含三个 Token 字段的 usage 对象，再断言日志行为。

### 7.5 *args 与 **kwargs

`*args` 收集位置参数为元组；`**kwargs` 收集关键字参数为字典。Mock 函数可以灵活接收原方法传入的参数，也可以检查调用契约：

```python
def fake_chat(*args, **kwargs):
    assert kwargs.get("json_mode") is True
    return valid_json  # 预先定义的合法 JSON 字符串
```

### 7.6 assert、pytest.raises、pytest.fail

| 工具 | 验证内容 |
|---|---|
| assert | 结果或条件是否满足预期 |
| pytest.raises | 是否抛出了指定异常或其子类 |
| pytest.fail | 一旦执行到该位置，主动使测试失败 |

```python
with pytest.raises(ValueError, match="输入不能为空"):
    planner.generate_plan("   ")
```

`match` 使用正则表达式搜索异常信息，而不是匹配日志；普通文字通常是子串匹配。`^` 和 `$` 表示开头和结尾位置，`.*` 匹配任意数量非换行字符，`\d+` 匹配一个或多个数字。若需严格匹配整个字符串可使用适当的锚点或完整匹配规则。

`exc_info.value` 是异常实例；`exc_info.type` 是异常类型；Pydantic 异常可以通过 `exc_info.value.errors()` 取得详细错误。`isinstance(result, TravelPlan)` 判断对象是否属于该类或其子类。

### 7.7 空白输入测试：两种行为验收

```python
def test_empty_input(monkeypatch):
    llm = LLMClient(api_key="fake", base_url="https://example.com/v1", model="fake")

    def fake_chat(*args, **kwargs):
        pytest.fail("空白输入不应该触发模型调用")

    monkeypatch.setattr(llm, "chat", fake_chat)
    planner = TravelPlanner(llm)
    with pytest.raises(ValueError, match="输入不能为空"):
        planner.generate_plan("   ")
```

正确路径：generate_plan 识别空白 → 抛出 ValueError → pytest 捕获 → 测试通过；fake_chat 不执行。

错误路径：输入未被拦截 → 若继续调用 llm.chat → fake_chat 执行 pytest.fail → 测试失败。如果函数没有抛出预期异常而直接返回，pytest.raises 同样会判定失败。

这不是正式业务中的两层数据校验，而是业务校验加上测试中的行为检查：必须拒绝空输入，且不能调用模型。`pass` 不能明确检测不应发生的调用。

### 7.8 业务层五项测试的数据设计

| 场景 | user_input | fake_chat 行为 | 预期 |
|---|---|---|---|
| 正常 | 正常需求 | 合法 JSON | TravelPlan 实例及正确字段 |
| 空输入 | 空白字符串 | 不应调用 | ValueError |
| 非法 JSON | 正常需求 | 返回语法错误 JSON | ValidationError / json_invalid |
| 非法字段 | 正常需求 | 返回合法 JSON，但字段违反约束 | ValidationError |
| API 异常 | 正常需求 | 抛出 APITimeoutError | 异常向上传递 |

异常应在 `with pytest.raises(...)` 内触发，不要提前调用业务方法，也不要对已经返回的 TravelPlan 再做 JSON 解析。测试应制造触发条件，而不是直接伪造被测模块本应产生的结果。

### 7.9 SDK 异常模拟与 HTTP 请求响应

```python
request = httpx.Request("POST", "https://example.com/v1/chat/completions")
raise APITimeoutError(request=request)
```

```python
request = httpx.Request("POST", "https://example.com/v1/chat/completions")
response = httpx.Response(status_code=401, request=request)
raise AuthenticationError("Unauthorized", response=response, body=None)
```

连接失败可能没有响应，因此 APIConnectionError 和 APITimeoutError 需要 request；认证失败属于 HTTP 状态异常，需要 response 和 body。构造这些对象不代表实际发送网络请求。注意不要在赋值语句的右括号后误加逗号，否则会产生单元素元组。

### 7.10 测试如何触发？

```text
真实运行：python -m week4.main
    main.py → TravelPlanner → LLMClient → SDK → API（合法输入时）
    空输入由 TravelPlanner 拒绝，main 捕获异常。

自动测试：python -m pytest week4 -v
    pytest → 自动发现 test_*.py 和 test_* 函数
    → 测试函数准备 Mock → 调用真实的被测业务函数
    → 断言 / 捕获异常 → PASSED 或 FAILED
```

main.py 无需导入测试文件。真实运行不会自动触发 pytest；两套流程只是调用同一份业务代码。

参考：[pytest monkeypatch](https://docs.pytest.org/en/stable/how-to/monkeypatch.html)、[pytest API](https://docs.pytest.org/en/stable/reference/reference.html)、[SimpleNamespace](https://docs.python.org/zh-cn/3/library/types.html#types.SimpleNamespace)、[SDK 异常源码](https://github.com/openai/openai-python/blob/main/src/openai/_exceptions.py)。

## 8. 易错点速查

| 曾遇到的问题 | 正确理解或修正 |
|---|---|
| 类体中引用 start | 局部计时变量必须在 chat 内使用 |
| APIError 捕获后只记录日志 | 裸 raise，保留异常传播 |
| json_mode 传给构造函数 | 传给 chat() |
| 将 JSON 字符串与字典直接比较 | 比较字符串或先 json.loads |
| Mock llm.create | 定位到 llm.client.chat.completions.create |
| fake_create 直接抛 ValueError 测空内容 | 返回空 content，让被测代码主动抛出 |
| Request 和 Response 混淆 | 根据异常构造参数选择对象 |
| request = httpx.Request(...), | 去掉逗号，避免变成元组 |
| generate_plan 不传参数测试空输入 | 传入 "" 或 "   "；缺少参数是 TypeError |
| 在 pytest.raises 外触发异常 | 将被测函数调用移入 with 块 |
| 用字符串 "2000" 测非法预算 | 默认可能自动转换；使用确定违反约束的数据 |
| exc_info.value.type | 使用 exc_info.type 或 type(exc_info.value) |
| 业务层内调用 input() | 入口层负责输入，业务层接收参数 |
| 捕获 ValidationError 后转普通 ValueError | 保留具体异常类型供上层区分 |

## 9. 本周验收与常用命令

第四周 16 项测试全部通过，其中 LLMClient 6 项、TravelPlan 5 项、TravelPlanner 5 项。首月三个测试目录合计通过 40 项。测试使用模拟响应，未验证真实模型服务。

```bash
# 运行 CLI
python -m week4.main
# 单个测试
python -m pytest week4/test_travel_planner.py::test_empty_input -v
# 单个测试文件
python -m pytest week4/test_travel_planner.py -v
# 第四周全部测试（16 项）
python -m pytest week4 -v
# 整个项目的测试
python -m pytest -v week2 week3 week4
# 检查并提交（确认无密钥等敏感文件）
git status
git add week4/main.py week4/travel_planner.py week4/test_travel_planner.py
git diff --cached
git commit -m "feat: integrate travel planner and complete week4"
```

## 10. 自测与下一阶段衔接

不看代码，尝试解释：

1. 为什么 messages 需要主动传入历史？
2. 为什么 JSON Mode 不能替代 Pydantic？
3. 为什么 LLMClient 不应该直接返回 TravelPlan？
4. 为什么 json_mode 属于自定义参数，而 response_format 是 SDK 参数？
5. 为什么具体异常要先于父类捕获，为什么要裸 raise？
6. 为什么 Mock SDK 返回对象需要 SimpleNamespace，而 Mock chat 只需字符串？
7. 为什么业务层不能直接读取终端输入？
8. 为什么下级测试通过仍需业务层测试？
9. pytest.raises 与 pytest.fail 在空白输入测试中分别验证什么？
10. 单元测试、集成测试和 E2E 有何区别？main.py 为什么不需要导入测试文件？

第二个月可复用的基础能力：

| 已有组件或知识 | Agent 中的用途 |
|---|---|
| Week3 Weather Client | 外部工具的执行模块 |
| LLMClient | 模型调用层；后续需扩展 tool calls 等返回结构 |
| Pydantic | 工具参数与结构化输出校验 |
| Prompt、messages | 任务指令与上下文管理 |
| asyncio | 适合并发执行的外部工具任务 |
| TravelPlanner | 业务编排、依赖注入的基础 |
| pytest、Mock、分层测试 | 验证工具选择、参数传递、异常和停止条件 |

当前 TravelPlanner 仍是固定流程的 LLM 应用，不是已经具备自主工具决策的 Agent。下一阶段重点是 Tool Calling、工具注册与执行、模型和工具之间的消息循环、停止条件以及相关测试，而非推倒重写本月成果。

**本周核心收获：不仅要让一个模块运行成功，还要明确模块职责、输入输出契约、异常边界和测试边界，使多个模块能够可靠协作。**
