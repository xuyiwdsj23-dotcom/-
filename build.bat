@echo off
REM AI Web Reader - 构建脚本

setlocal

REM 设置颜色
echo.
echo [92m========================================[0m
echo [92m      AI Web Reader 构建脚本[0m
echo [92m========================================[0m
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [91m错误: Python 未安装或未添加到系统 PATH[0m
    pause
    exit /b 1
)

echo [93m1. 安装依赖包...[0m
echo.
python -m pip install -r requirements.txt --upgrade
if %ERRORLEVEL% neq 0 (
    echo [91m错误: 依赖包安装失败[0m
    pause
    exit /b 1
)

echo.
echo [93m2. 使用 PyInstaller 构建可执行文件...[0m
echo.
python -m pyinstaller ai_web_reader.spec
if %ERRORLEVEL% neq 0 (
    echo [91m错误: PyInstaller 构建失败[0m
    pause
    exit /b 1
)

echo.
echo [93m3. 复制必要文件到输出目录...[0m
echo.

REM 复制配置文件
if exist .env (
    copy .env dist\AIWebReader\ >nul
)

REM 复制 README.md
if exist README.md (
    copy README.md dist\AIWebReader\ >nul
)

echo.
echo [92m构建完成！[0m
echo.
echo [93m输出目录:[0m dist\AIWebReader\
echo [93m可执行文件:[0m dist\AIWebReader\AIWebReader.exe
echo.
echo [92m========================================[0m
echo [92m      构建成功！[0m
echo [92m========================================[0m
echo.

pause