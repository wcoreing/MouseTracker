#!/bin/bash

# Docker打包脚本
# 用于在macOS上生成Windows兼容的EXE文件

set -e

# 路径配置
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "🚀 Docker Windows打包工具"
echo "=========================="

# 检查Docker是否运行
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker未运行，请启动Docker Desktop"
    exit 1
fi

# 切换到项目根目录
cd "$PROJECT_ROOT"

# 创建dist目录
mkdir -p dist

echo "📦 开始构建Docker镜像..."
docker build -f docker/Dockerfile.simple -t mouse-tracker-builder .

echo "🔨 开始打包..."
docker run --rm \
    -v "$(pwd)/dist:/app/dist" \
    -v "$(pwd):/app" \
    mouse-tracker-builder \
    python scripts/build_windows.py

echo ""
echo "🎉 打包完成！"
echo "生成的文件："
ls -la dist/

echo ""
echo "📋 使用说明："
echo "1. 将 dist/ 目录复制到Windows系统"
echo "2. 双击 鼠标轨迹录制器.exe 运行"
echo "3. 或运行 install.bat 进行系统安装"

# 创建压缩包
if command -v zip > /dev/null; then
    echo ""
    echo "📦 创建分发包..."
    cd dist
    zip -r ../鼠标轨迹录制器-Windows版本.zip .
    cd ..
    echo "✅ 分发包已创建: 鼠标轨迹录制器-Windows版本.zip"
fi

echo ""
echo "🏁 全部完成！"