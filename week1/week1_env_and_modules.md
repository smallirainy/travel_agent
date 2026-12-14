# Week 1 · 环境配置与模块拆分


1. 创建agent_learning文件夹（或者你自己的项目文件夹，自命名）

2. 初始化git:

   ```cmd
   git init
   ```

3. 创建gitignore文件：

   ```PS
   New-Item .gitignore
   ```

4. 配置环境变量：
   在项目根目录的 `.env` 中配置 API_KEY 和 API_BASE_URL，参考 [.env.example](../.env.example)。

   注意不要将 .env 提交到仓库。

5. 写一个main.py来测试样例key和url是否加载成功：

   ```python
   from week1.client import get_api_status

   def main():
       apiStatus=get_api_status()
       print("BASE_URL:",apiStatus.base_url)
       print("API_KEY EXISTS:",apiStatus.has_api_key)

   if __name__ == "__main__":
       main()


   ```

   在仓库根目录运行 `python -m week1.main` 检查配置。

6. 完成四个模块的编写

   - `config.py` 管配置；
   - `model.py` 管数据结构；
   - `client.py` 管调用逻辑；
   - `main.py` 管程序入口

7. 检查并提交选中的文件

```powershell
git add .gitignore .env.example week1/config.py week1/client.py week1/model.py week1/main.py
git diff --cached
git commit -m "你的提交描述"
```

8. 其余部分作用：

- .venv: _venv_ 是Python自带的虚拟环境管理工具，可为不同项目创建**隔离的Python运行环境**，避免依赖冲突并方便管理。

- .gitignore:**.gitignore 是 Git 中用于指定哪些文件或目录不被版本控制跟踪的配置文件**。

- requirements.txt:用于安装需要的第三方文件和模块
