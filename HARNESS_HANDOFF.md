# Agent Harness 练习项目交接

## 项目目标

用 Python 和 OpenAI SDK 从零练习 Agent Harness，先理解 CLI 多轮对话，再跑通模型请求工具、Python 执行工具、工具结果回传、模型给出最终回答的过程。依赖用 `uv` 管理，日常在 VS Code 中开发。每一步保持小而可运行，结合代码和实际消息讲清楚机制。

## 当前成果

现有代码已具备 CLI 多轮聊天的结构。CLI 在一次进程内复用同一个 `history`，每轮追加用户输入和模型回复。初版 `agent_loop` 预留了最多 10 次模型调用的循环，同一轮里收到普通文本回复后会退出。

| 文件 | 当前职责 |
| --- | --- |
| `main.py` | CLI 入口。读取用户输入，维护 `history`，执行 `agent_loop(history)`，显示最后一条有效的 assistant 回复。输入空行、`q` 或 `exit` 时退出，也处理 EOF 和 Ctrl+C。 |
| `cli.py` | 复用 Rich 的终端输入和显示。提供 `read_input(prompt="你 > ")` 和 `print_markdown(content, title=None)`。模型回复的原始字符串仍保存在 `history` 中。 |
| `agent.py` | 用 `get_system_prompt()` 组装本轮指令，调用模型，把 assistant 消息写回列表，检查 `tool_calls` 决定是否结束。现有异常分支会把 LLM 错误写成 assistant 消息。 |
| `llm.py` | 调用 OpenAI SDK 的 `client.chat.completions.create()`，在请求时将 system prompt 放到消息列表开头。目前没有传入 `tools`。 |
| `config.py` | 加载 `.env`，初始化 OpenAI client。读取 `OPENAI_API_KEY`、可选的 `OPENAI_BASE_URL`、`MODEL_ID`（默认 `gpt-4o-mini`）和 `DEFAULT_MAX_TOKENS`（默认 8000）。 |
| `prompt.py` | 提供基础角色指令和 `get_system_prompt()`。 |
| `utils.py` | 使用 `message.model_dump(exclude_none=True)` 将 SDK 消息转换成字典，并设定 `role="assistant"`。 |

两层循环对应两个边界：

- `main.py` 外层循环处理多条用户输入。历史记录在多轮之间复用。
- `agent.py` 内层循环处理一条用户输入需要的多步模型调用。当前还缺少实际执行工具和回传结果的分支。

## 启动和验证

- 项目采用根目录平铺结构。用 VS Code 直接打开包含 `main.py` 的项目目录，从该目录执行 `uv run main.py`。同级导入统一用 `from agent import agent_loop`、`from cli import print_markdown, read_input` 这样的写法。
- 旧入口中的 `from .agent import agent_loop` 已复现会让直接运行脚本触发 `ImportError: attempted relative import with no known parent package`。修订入口已使用同级导入。
- VS Code 曾自动补出 `from harness.cli import ...`。若仍出现，先确认编辑器打开的是项目根目录，再检查 Pylance 的 `python.analysis.extraPaths` 是否加进了父目录。
- 依赖包括 `openai`、`python-dotenv` 和 `rich`。如果项目尚未安装 Rich，运行 `uv add rich`。启动前配置 `OPENAI_API_KEY`。
- 已检查交接所基于的 Python 文件语法。这个对话的运行环境缺少 Rich，未验证完整终端渲染，也没有调用真实模型 API。先检查实际项目是否已经合入两份 CLI 修订文件，以及本地是否已跑通。

如果实际项目仍是上传时的版本，可参考 [cli.py](https://chatgpt.com/library?file_id=libfile_b412918e7a188191b61a8e6b60ea428f&account_id=personal) 和 [main(1).py](https://chatgpt.com/library?file_id=libfile_7c6cde46b82c819183ab774d473bf1d8&account_id=personal)。后者是修订入口，放到项目根目录时使用文件名 `main.py`。

## 建议下一步：跑通一个工具调用

先选一个无副作用的 Python 函数，例如 `add(a, b)`。在现有 Chat Completions 的调用链上做最小改动：

1. 在 `llm.py` 的请求里传入这个函数的工具定义。模型可以据此返回函数名和参数。
2. 在 `agent_loop` 内把包含 `tool_calls` 的 assistant 消息追加到 `history`，取出工具名和 JSON 参数，调用对应的 Python 函数。
3. 为每条调用追加一条 `role="tool"` 的消息，带上对应的 `tool_call_id` 和字符串结果，再进入下一次模型调用。收到没有工具调用的 assistant 消息后结束，并由 CLI 显示回复。

用一条普通问候和一条“请用 add 工具算 17 + 28”验收。工具场景中观察实际消息顺序 `user → assistant(tool_calls) → tool → assistant(最终回复)`，确认终端给出 45。讲解时用这次运行说明模型如何请求执行，以及 harness 如何执行函数、回传结果和决定是否继续循环。

接手时以实际项目目录为准，先确认当前代码和依赖，再按一个小步骤推进。教学重点是能跟着代码和消息走完一轮工具调用。
