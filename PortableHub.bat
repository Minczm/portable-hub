@echo off
chcp 65001 >nul 2>&1
title PortableHub

cd /d "%~dp0"

:: 查找 Python
where pythonw >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未找到 Python，请先安装 Python 3.11+ 并添加到 PATH。
    pause
    exit /b 1
)

:: 检查依赖是否已安装
python -c "import PySide6" >nul 2>&1
if %errorlevel% neq 0 (
    echo [提示] 首次运行，正在安装依赖...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [错误] 依赖安装失败，请检查网络连接。
        pause
        exit /b 1
    )
    echo [提示] 依赖安装完成！
)

:: 启动应用（pythonw 无控制台窗口）
start "" pythonw PortableHub.pyw
