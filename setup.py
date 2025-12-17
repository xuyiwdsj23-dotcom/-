import os
import sys
from cx_Freeze import setup, Executable

# 获取当前目录
current_dir = os.path.dirname(os.path.abspath(__file__))

# 构建选项
build_exe_options = {
    "packages": [
        "streamlit", "requests", "bs4", "selenium", "webdriver_manager",
        "yt_dlp", "cv2", "whisper", "pytesseract", "transformers",
        "openai", "dotenv", "PIL", "numpy", "tempfile"
    ],
    "include_files": [
        # 添加必要的资源文件
    ],
    "excludes": [
        "tkinter", "matplotlib", "scipy"  # 排除不需要的包
    ],
    "optimize": 2,
    "include_msvcr": True
}

# 基础选项
base = None
if sys.platform == "win32":
    base = "Win32GUI"  # 隐藏控制台窗口

# 可执行文件配置
executables = [
    Executable(
        script="run_app.py",
        base=base,
        target_name="AIWebReader.exe",
        icon=None,  # 可以添加图标文件
        shortcut_name="AI Web Reader",
        shortcut_dir="DesktopFolder"
    )
]

# 设置配置
setup(
    name="AIWebReader",
    version="1.0.0",
    description="AI Web Reader - 能够读取网页内容并理解视频的AI系统",
    options={"build_exe": build_exe_options},
    executables=executables
)
