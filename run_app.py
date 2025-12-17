import os
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

# 获取当前目录
current_dir = Path(__file__).parent

# 定义Streamlit应用文件路径
app_file = current_dir / "app.py"

def run_streamlit():
    """
    启动Streamlit应用程序
    """
    # 构建Streamlit命令
    cmd = [
        sys.executable,
        "-m", "streamlit",
        "run",
        str(app_file),
        "--server.headless", "false",
        "--server.port", "8501",
        "--server.address", "localhost"
    ]
    
    print(f"启动Streamlit应用: {' '.join(cmd)}")
    
    # 启动Streamlit进程
    process = subprocess.Popen(
        cmd,
        cwd=str(current_dir),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # 等待服务器启动
    time.sleep(3)
    
    # 打开浏览器
    webbrowser.open("http://localhost:8501")
    
    print("Streamlit应用已启动，浏览器已打开")
    print("按 Ctrl+C 停止应用")
    
    try:
        # 等待进程结束
        process.wait()
    except KeyboardInterrupt:
        print("\n正在停止应用...")
        process.terminate()
        process.wait()
        print("应用已停止")

if __name__ == "__main__":
    run_streamlit()
