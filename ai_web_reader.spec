# AI Web Reader - PyInstaller Spec File

import os
import sys
from PyInstaller.building.build_main import Analysis, PYZ, EXE, COLLECT
from PyInstaller.building.api import BUNDLE

# 获取当前目录
current_dir = os.path.dirname(os.path.abspath(__file__))

base = None
if sys.platform == 'win32':
    base = 'Win32GUI'  # 隐藏控制台窗口

# 分析脚本
a = Analysis(
    ['run_app.py'],
    pathex=[current_dir],
    binaries=[],
    datas=[],
    hiddenimports=[
        'streamlit', 'streamlit.runtime.scriptrunner.magic_funcs',
        'requests', 'bs4', 'selenium', 'webdriver_manager',
        'yt_dlp', 'cv2', 'whisper', 'pytesseract', 'transformers',
        'openai', 'dotenv', 'PIL', 'numpy', 'tempfile',
        # Streamlit 隐藏依赖
        'altair', 'pandas', 'plotly', 'pyarrow',
        # 其他可能的隐藏依赖
        'streamlit.runtime.scriptrunner',
        'streamlit.web.server.websocket_headers',
        'streamlit.web.server.browser'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter', 'matplotlib', 'scipy', 'ipykernel',
        'jupyter_client', 'notebook', 'spyder',
        'pytest', 'test', 'tests', 'examples',
        'doc', 'docs'
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False
)

# 创建Python归档文件
pyz = PYZ(a.pure, a.zipped_data, cipher=None)

# 创建可执行文件
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='AIWebReader',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False if base == 'Win32GUI' else True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
    contents_directory='.'
)

# 收集所有文件
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='AIWeb