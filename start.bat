@echo off
chcp 65001 >nul
echo ==========================================
echo     抖音视频下载器 - 启动脚本
echo ==========================================
echo.

:: 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.8或更高版本
    pause
    exit /b 1
)

echo [1/3] 检查Python环境... 通过
echo.

:: 检查依赖是否安装
echo [2/3] 检查依赖...
python -c "import fastapi" >nul 2>&1
if errorlevel 1 (
    echo 正在安装依赖...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
)
echo 依赖检查完成
echo.

:: 创建下载目录
if not exist downloads mkdir downloads

:: 启动服务
echo [3/3] 启动服务...
echo.
echo ==========================================
echo 服务启动成功！
echo 请在浏览器访问: http://localhost:8000
echo 按 Ctrl+C 停止服务
echo ==========================================
echo.

python main.py

pause