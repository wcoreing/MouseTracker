@echo off
echo ================================================
echo     鼠标轨迹录制器 - 一键打包脚本
echo ================================================
echo.

REM 设置编码为UTF-8
chcp 65001 > nul

REM 切换到项目根目录
cd /d "%~dp0.."

echo 🔍 检查Python环境...
python --version
if %errorlevel% neq 0 (
    echo ❌ Python未安装或未添加到PATH
    echo 请先安装Python 3.8或更高版本
    pause
    exit /b 1
)

echo.
echo 📦 安装打包依赖...
pip install -r build\requirements-build.txt
if %errorlevel% neq 0 (
    echo ❌ 依赖安装失败
    pause
    exit /b 1
)

echo.
echo 🧹 清理之前的构建文件...
if exist build\build rmdir /s /q build\build
if exist dist rmdir /s /q dist

echo.
echo 🔨 开始打包...
pyinstaller --clean build\spec\MouseTracker.spec

if %errorlevel% neq 0 (
    echo ❌ 打包失败
    pause
    exit /b 1
)

echo.
echo 📝 创建说明文件...
python scripts\build_windows.py

echo.
echo ================================================
echo           打包完成！
echo ================================================
echo 生成的文件位于 dist/ 目录中
echo 请将整个 dist/ 目录复制到Windows系统使用
echo ================================================
pause