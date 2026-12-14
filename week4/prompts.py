def build_travel_prompt(
    destination: str,
    days: int,
    budget: float,
    vehicle: str
) -> str:
    return f"""
你是一名专业的旅行规划助手。

任务：
制定{destination}{days}日游计划。

限制：
1. 预算不超过{budget}元。
2. 优先使用{vehicle}的交通方式。

输出格式：
按日期列出景点、交通方式和预计费用。
""".strip()

def build_classify_prompt(text:str) -> str:
    return f"""
任务：
判断用户的意图属于旅游、购物、学习还是其他。

示例：
输入：给我一份重庆7日游计划。
输出：旅游

输入：帮我推荐一台笔记本电脑。
输出：购物

输入：如何学习Python？
输出：学习

要求：
只返回对应的类别。

用户输入：
{text}
""".strip()

def build_summary_prompt(text: str) -> str:
    return f"""
你是一名专业的文本总结助手。

任务：
总结以下文本的核心内容。

要求：
1. 保留关键信息。
2. 删除重复和无关内容。
3. 不添加原文中不存在的信息。
4. 控制在100字以内。

待总结文本：
{text}
""".strip()
# 信息提取
def build_extract_prompt(text: str) -> str:
    return f"""
任务：
从用户输入中提取旅行相关信息。

要求：
1. 提取目的地、旅行天数、预算、交通方式。
2. 天数统一使用天作为单位，半个月按15天处理。
3. 预算统一使用元(CNY)作为单位。
4. 未提供的信息返回null，不得自行编造。
5. 严格按照示例格式输出，不添加额外解释。

示例一：
输入：
给我一份重庆7日游的旅行计划，不要超过1500元，最好是坐公交。

输出：
目的地：重庆
天数：7
预算：1500
交通方式：公交

示例二：
输入：
我要去杭州旅游半个月，大概20000元预算，其他的按照性价比安排。

输出：
目的地：杭州
天数：15
预算：20000
交通方式：null

待提取文本：
{text}
""".strip()


def build_travel_json_prompt(text: str) -> str:
    return f"""
    你是一名旅行规划助手。

    请根据用户需求生成旅行计划。

    要求：
    1. 只输出合法的 JSON。
    2. 不要输出 Markdown 代码块或额外解释。
    3. 必须包含 destination、days、budget、places。
    4. places 是对象数组，每个对象包含 name 和 city。
    5. days 为整数，budget 为数字。

    JSON 格式示例：
    {{
        "destination": "重庆",
        "days": 3,
        "budget": 1500,
        "places": [
            {{"name": "洪崖洞", "city": "重庆"}}
        ]
    }}

    用户需求：
    {text}
    """.strip()