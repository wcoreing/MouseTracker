# 使用 Ubuntu 22.04 作为基础镜像
FROM ubuntu:22.04

# 设置非交互模式
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONIOENCODING=utf-8

# 更新系统并安装基础依赖
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    wget \
    curl \
    unzip \
    xvfb \
    wine64 \
    winetricks \
    && rm -rf /var/lib/apt/lists/*

# 设置工作目录
WORKDIR /app

# 配置 Wine
ENV WINEPREFIX=/root/.wine
ENV WINEARCH=win64
RUN wine64 --version

# 初始化 Wine（需要 Xvfb 虚拟显示）
RUN Xvfb :0 -screen 0 1024x768x16 & \
    export DISPLAY=:0 && \
    winecfg && \
    sleep 5

# 下载并安装 Python for Windows in Wine
RUN Xvfb :0 -screen 0 1024x768x16 & \
    export DISPLAY=:0 && \
    wget https://www.python.org/ftp/python/3.10.11/python-3.10.11-amd64.exe -O /tmp/python-installer.exe && \
    wine64 /tmp/python-installer.exe /quiet InstallAllUsers=1 PrependPath=1 Include_test=0 && \
    rm /tmp/python-installer.exe

# 设置 Wine Python 路径
ENV WINEPYTHON="wine64 /root/.wine/drive_c/Program Files/Python310/python.exe"

# 复制项目文件
COPY . /app/

# 安装依赖
RUN Xvfb :0 -screen 0 1024x768x16 & \
    export DISPLAY=:0 && \
    cd /app && \
    $WINEPYTHON -m pip install --upgrade pip && \
    $WINEPYTHON -m pip install -r requirements-build.txt

# 创建打包脚本
RUN echo '#!/bin/bash\n\
set -e\n\
export DISPLAY=:0\n\
Xvfb :0 -screen 0 1024x768x16 &\n\
XVFB_PID=$!\n\
sleep 2\n\
cd /app\n\
wine64 "/root/.wine/drive_c/Program Files/Python310/python.exe" build_windows.py\n\
kill $XVFB_PID\n\
echo "Build completed. Files are in /app/dist/"\n\
ls -la /app/dist/\n\
' > /usr/local/bin/build.sh && chmod +x /usr/local/bin/build.sh

# 暴露输出目录
VOLUME ["/app/dist"]

# 默认命令
CMD ["/usr/local/bin/build.sh"]