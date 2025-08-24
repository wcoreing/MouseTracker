# 项目文件结构说明

## 📁 新的目录结构（已重新组织）

项目已按功能重新组织，分离了源代码、构建配置、打包脚本等，结构更加清晰专业。

### 🎯 核心源代码 - `src/`
```
src/
├── widget.py          # 主程序，完整的鼠标轨迹录制器
└── launcher.py        # Windows启动器
```

### 🛠️ 构建配置 - `build/`
```
build/
├── spec/
│   └── MouseTracker.spec    # PyInstaller配置文件
├── requirements-build.txt   # 打包依赖清单
└── version.txt             # Windows版本信息
```

### 📜 打包脚本 - `scripts/`
```
scripts/
├── build_windows.py        # 自动化打包脚本
├── build.bat              # Windows批处理脚本
├── docker-build.sh        # Docker构建脚本
└── docker-compose.yml     # Docker Compose配置
```

### 🐳 Docker配置 - `docker/`
```
docker/
├── Dockerfile             # Wine模拟环境（实验性）
└── Dockerfile.simple      # 简化打包环境（推荐）
```

### 📚 文档 - `docs/`
```
docs/
├── README.md              # 详细项目说明
├── BUILD_GUIDE.md         # 构建指南
├── WINDOWS_BUILD_GUIDE.md # Windows打包指南
├── DOCKER_BUILD_GUIDE.md  # Docker使用指南
└── PROJECT_STRUCTURE.md   # 项目结构说明
```

### ☁️ CI/CD - `.github/`
```
.github/
└── workflows/
    └── build-windows.yml  # GitHub Actions自动构建
```

### 📤 输出目录 - `dist/`
```
dist/
├── 鼠标轨迹录制器.exe      # Windows可执行文件
├── install.bat           # Windows安装脚本
└── README.txt           # 用户使用说明
```

## 🎯 使用方法

### 开发运行
```bash
# 从项目根目录运行
python src/widget.py
```

### Windows打包
```bash
# 方法1: 使用构建脚本
python scripts/build_windows.py

# 方法2: 使用批处理（Windows）
scripts/build.bat

# 方法3: 使用Docker
scripts/docker-build.sh
```

### Docker打包
```bash
# 从scripts目录运行
cd scripts
docker-compose up python-builder

# 或使用构建脚本
./docker-build.sh
```

## ✅ 重新组织的优势

1. **功能分离**: 源代码、构建配置、打包脚本分别存放
2. **结构清晰**: 一目了然的目录组织
3. **易于维护**: 相关文件集中管理
4. **专业化**: 符合大型项目的组织规范
5. **路径明确**: 避免根目录混乱

## 🗂️ 与原结构对比

### 原结构（混乱）
```
mh2/
├── widget.py           # 混在根目录
├── MouseTracker.spec   # 混在根目录
├── build_windows.py    # 混在根目录
├── Dockerfile         # 混在根目录
├── README.md          # 混在根目录
└── ...                # 其他文件混乱
```

### 新结构（清晰）
```
mh2/
├── src/               # 源代码
├── build/             # 构建配置
├── scripts/           # 打包脚本  
├── docker/            # Docker配置
├── docs/              # 文档
├── .github/           # CI/CD
└── dist/              # 输出
```

## 🔧 路径更新

所有脚本和配置文件都已更新路径引用：

- ✅ `MouseTracker.spec` 已更新源文件路径
- ✅ `build_windows.py` 已更新所有路径配置
- ✅ `docker-compose.yml` 已更新构建上下文
- ✅ `build.bat` 已更新Windows批处理路径
- ✅ GitHub Actions已更新工作流路径

现在项目结构更加专业和清晰！🚀