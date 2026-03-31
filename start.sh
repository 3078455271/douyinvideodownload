#!/bin/bash

echo "=========================================="
echo "     抖音视频下载器 - 启动脚本"
echo "=========================================="
echo ""

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未检测到Python3，请先安装"
    exit 1
fi

echo "[1/3] 检查Python环境... 通过"
echo ""

# 检查依赖
echo "[2/3] 检查依赖..."
python3 -c "import fastapi" 2>/dev/null || pip3 install -r requirements.txt
echo "依赖检查完成"
echo ""

# 创建下载目录
mkdir -p downloads

# 启动服务
echo "[3/3] 启动服务..."
echo ""
echo "=========================================="
echo "服务启动成功！"
echo "请在浏览器访问: http://localhost:8000"
echo "按 Ctrl+C 停止服务"
echo "=========================================="
echo ""

python3 main.py