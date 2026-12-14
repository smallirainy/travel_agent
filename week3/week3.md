# Week 3：HTTP 客户端与异步基础总结

## 一、核心知识点

### 1. HTTP 客户端：HTTPX

- `httpx.get()`：发送同步 HTTP 请求。
- `await client.get()`：发送异步 HTTP 请求。
- `response.raise_for_status()`：HTTP 状态码异常时主动抛出异常。
- `response.json()`：将 JSON 响应解析为 Python 数据。

**关键区别：**
- 同步请求：等待当前请求完成后再继续。
- 异步请求：等待 I/O 时，事件循环可以推进其他协程。

### 2. Pydantic 参数校验

使用 `BaseModel` 定义请求参数：

```python
class ForecastRequest(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    forecast_days: int = Field(default=7, ge=1, le=16)
```

常用知识点：

- `Field()`：设置默认值、范围和字段描述。
- `ge`：大于等于。
- `le`：小于等于。
- `model_dump()`：将模型实例转换为字典，方便传递 API 参数。

### 3. 异常处理与重试机制

常见异常：

| 异常 | 含义 |
|---|---|
| `TimeoutException` | 请求超时 |
| `NetworkError` | 网络传输错误 |
| `HTTPStatusError` | HTTP 状态码错误 |
| `RequestError` | 请求相关错误的基类 |
| `JSONDecodeError` | JSON 解析失败 |

重试机制：

```python
for attempts in range(MAX_RETRIES):
    try:
        ...
    except httpx.TimeoutException:
        await asyncio.sleep(1)
        continue
```

注意：`range(5)` 表示最多执行 5 次请求，而不是初始请求之外再重试 5 次。

### 4. 异步编程基础

| 知识点 | 作用 |
|---|---|
| `async def` | 定义协程函数 |
| `await` | 等待一个可等待对象完成 |
| `asyncio.run()` | 启动异步程序 |
| `asyncio.sleep()` | 异步等待，不阻塞事件循环 |
| `asyncio.gather()` | 并发调度多个协程并等待结果 |
| `httpx.AsyncClient` | 创建异步 HTTP 客户端 |

典型结构：

```python
async def main():
    async with httpx.AsyncClient() as client:
        results = await asyncio.gather(
            get_weather_async(52.52, 13.41, client),
            get_weather_async(52.52, 13.45, client)
        )
```

`gather()` 的结果顺序与传入协程的顺序一致。

### 5. 单元测试与 MockTransport

`httpx.MockTransport` 可以拦截 HTTP 请求，让测试不必真正访问网络。

```python
def mock_handler(request):
    return httpx.Response(
        200,
        json={"hourly": {"temperature_2m": [20.5]}},
        request=request
    )

transport = httpx.MockTransport(mock_handler)
```

配合 `AsyncClient`：

```python
async with httpx.AsyncClient(transport=transport) as client:
    result = await get_weather_async(52.52, 13.41, client)
```

`monkeypatch` 则可以临时替换函数或属性，例如替换 `asyncio.sleep`，避免测试时真的等待。

### 6. 性能计时

使用 `time.perf_counter()` 测量代码执行耗时：

```python
start = time.perf_counter()

# 执行任务

elapsed = time.perf_counter() - start
print(f"耗时：{elapsed:.2f} 秒")
```

本次实验结果：

| 执行方式 | 耗时 |
|---|---:|
| 顺序执行 | 1.69 秒 |
| 并发执行 | 0.78 秒 |

本次并发执行节省约 0.91 秒，耗时减少约 54%。

说明：异步并发不会让单个网络请求本身变快，而是利用等待 I/O 的时间推进其他任务。

---

## 二、遇到的问题与解决方法

### 1. 异步函数没有执行

错误：

```python
result = get_weather_async(...)
```

问题：只创建了协程对象，没有真正等待执行。

正确：

```python
result = await get_weather_async(...)
```

### 2. MockTransport 与 monkeypatch 混淆

- 同步版本调用 `httpx.get()`，可以使用 `monkeypatch` 替换对应函数。
- 异步版本调用 `client.get()`，应使用 `MockTransport` 模拟请求。
- `MockTransport` 的 handler 是普通同步函数，不需要 `async def`。

### 3. 测试中的 sleep 导致等待过久

解决：替换 `asyncio.sleep`，跳过实际等待。

```python
async def mock_sleep(seconds):
    pass

monkeypatch.setattr(
    weather_client_async.asyncio,
    "sleep",
    mock_sleep
)
```

### 4. JSONDecodeError 如何模拟？

不要直接返回一个异常对象，而是构造错误 JSON：

```python
return httpx.Response(
    200,
    text="{invalid json",
    request=request
)
```

让实际的 `response.json()` 触发解析异常。

### 5. 网络连接超时

运行真实 API 时遇到 `httpx.ConnectTimeout`。

排查方向：
- 检查网络连接。
- 检查代理或防火墙。
- 适当增加 timeout。
- 区分真实网络故障和代码逻辑错误。

---

## 三、开发与测试中的 Tips

1. **异常捕获顺序：** 具体异常放在更宽泛的异常之前，避免被父类捕获。
2. **异常不要静默处理：** 最终失败时使用 `raise` 抛出异常。
3. **客户端复用：** 在 `main()` 中创建一个 `AsyncClient`，传给多个请求，避免重复创建。
4. **资源管理：** 使用 `async with`，让客户端在退出时自动关闭。
5. **测试隔离：** 用 MockTransport 模拟网络，不依赖真实 API。
6. **测试重试：** 使用计数器记录请求次数，验证重试是否符合预期。
7. **await 判断：** 调用异步函数、异步请求和异步 sleep 时需要 `await`。
8. **限流：** `asyncio.Semaphore` 可以限制同时运行的协程数量，本阶段只需了解用途，不必深入实现。

---

## 四、第三周最终验收

- [x] 使用 HTTPX 完成同步请求。
- [x] 使用 AsyncClient 完成异步请求。
- [x] 使用 Pydantic 校验 API 参数。
- [x] 实现 timeout 和有限重试。
- [x] 实现异常分类与日志记录。
- [x] 使用 pytest 编写测试。
- [x] 使用 MockTransport 模拟请求和异常。
- [x] 使用 asyncio.gather 实现并发请求。
- [x] 使用 perf_counter 对比顺序与并发耗时。

## 五、本周最重要的收获

第三周真正需要掌握的不是 HTTPX 的所有接口，而是理解一条完整的程序通信链路：

**参数校验 → 发起 HTTP 请求 → 等待响应 → 解析数据 → 异常处理 → 单元测试。**

同时理解同步与异步的区别，知道什么时候使用 `await` 和 `gather()`。

这些知识将成为下一阶段调用 LLM API、构建 Agent 应用的基础。

<img src="week3_summary.png" alt="Week 3 Summary" width="600">
