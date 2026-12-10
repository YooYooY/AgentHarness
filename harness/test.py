# 导入 subprocess 模块
import subprocess

# 导入 sys 获取解释器路径
import sys

# 安全做法：用列表传参，避免 shell 解析
# 模拟包含特殊字符的用户输入
user_input = "hello & dir"
# 通过列表传参安全执行，输入作为字符串字面量传递
subprocess.run([sys.executable, "-c", f"print({user_input!r})"])
