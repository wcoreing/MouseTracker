# Docker 打包环境使用指南

## 🎯 解决方案概述

为了解决在macOS ARM64平台上无法生成Windows兼容EXE文件的问题，我们提供了多种Docker解决方案：

## 🚀 方案一：GitHub Actions云端打包（推荐）

### 使用步骤
1. **上传代码到GitHub**
2. **推送到main分支或手动触发工作流**
3. **下载生成的artifact**

### 优势
- ✅ 真正的Windows环境
- ✅ 100%兼容性保证
- ✅ 无需本地配置
- ✅ 自动化构建

### 使用方法
```bash
# 1. 初始化Git仓库（如果还没有）
git init
git add .
git commit -m "Initial commit"

# 2. 推送到GitHub
git remote add origin https://github.com/your-username/your-repo.git
git push -u origin main

# 3. 在GitHub上查看Actions标签页，下载构建产物
```

## 🐳 方案二：本地Docker打包（简单版）

### 环境要求
- Docker Desktop
- 8GB+ 内存

### 使用步骤

#### 快速开始
```bash
# 1. 构建并运行（一键操作）
docker-compose up python-builder

# 2. 查看生成的文件
ls -la dist/
```

#### 手动构建
```bash
# 1. 构建镜像
docker build -f Dockerfile.simple -t mouse-tracker-builder .

# 2. 运行容器
docker run --rm -v $(pwd)/dist:/app/dist mouse-tracker-builder

# 3. 查看结果
ls -la dist/
```

## 🍷 方案三：Wine模拟Windows环境（实验性）

### 使用步骤
```bash
# 构建并运行Wine环境
docker-compose up wine-builder
```

### 注意事项
- ⚠️ 构建时间较长（首次需要20-30分钟）
- ⚠️ 可能存在兼容性问题
- ⚠️ 仅作为实验性方案

## 📋 使用说明

### 准备工作
1. **确保Docker已安装并运行**
   ```bash
   docker --version
   docker-compose --version
   ```

2. **确保项目文件完整**
   ```
   mh2/
   ├── widget.py
   ├── launcher.py
   ├── MouseTracker.spec
   ├── build_windows.py
   ├── requirements-build.txt
   ├── Dockerfile.simple
   ├── docker-compose.yml
   └── .github/workflows/build-windows.yml
   ```

### 快速打包命令

#### 方法1：使用Docker Compose（推荐）
```bash
# 进入项目目录
cd /path/to/mh2

# 一键打包
docker-compose up python-builder

# 查看结果
ls -la dist/
```

#### 方法2：直接使用Docker
```bash
# 构建镜像
docker build -f Dockerfile.simple -t mouse-tracker .

# 运行打包
docker run --rm -v $(pwd)/dist:/app/dist mouse-tracker

# 查看结果
ls -la dist/
```

### 开发调试
```bash
# 启动开发容器
docker-compose run --rm dev

# 在容器内调试
python widget.py  # 测试主程序
python build_windows.py  # 测试打包脚本
```

## 🔧 故障排除

### 问题1：Docker构建失败
```bash
# 清理Docker缓存
docker system prune -f
docker-compose down
docker-compose up --build python-builder
```

### 问题2：权限问题
```bash
# 修复dist目录权限
sudo chown -R $USER:$USER dist/
```

### 问题3：依赖安装失败
```bash
# 检查网络连接，使用国内镜像
# 修改Dockerfile.simple中的pip install命令：
# RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements-build.txt
```

### 问题4：内存不足
```bash
# 增加Docker内存限制（Docker Desktop设置）
# 推荐: 8GB RAM, 4GB Swap
```

## 📊 方案对比

| 方案 | 兼容性 | 速度 | 复杂度 | 推荐度 |
|------|--------|------|--------|---------|
| GitHub Actions | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐ | 🏆 最推荐 |
| Docker简单版 | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | 🥈 本地首选 |
| Wine环境 | ⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⚠️ 实验性 |

## 🎉 成功标志

打包成功后，您将看到：
```
dist/
├── 鼠标轨迹录制器.exe    # 主要的Windows可执行文件
├── install.bat           # Windows安装脚本
└── README.txt           # 使用说明文档
```

## 💡 建议

1. **首选方案**：GitHub Actions（真正的Windows环境）
2. **本地方案**：Docker简单版（快速便捷）
3. **实验方案**：Wine环境（仅供研究）

选择适合您的方案开始打包吧！🚀