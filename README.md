# 鼠标轨迹录制器

基于PySide6的鼠标轨迹录制与重放工具，支持Windows打包。

## 🚀 快速开始

### 开发运行
```bash
# 安装依赖
pip install PySide6 pynput matplotlib

# 运行程序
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

## 📁 项目结构

```
mh2/
├── src/                 # 源代码
├── build/               # 构建配置
├── scripts/             # 打包脚本
├── docker/              # Docker配置
├── docs/                # 详细文档
├── .github/             # GitHub Actions
└── dist/                # 输出目录
```

## 📚 详细文档

- [构建指南](docs/BUILD_GUIDE.md)
- [Windows打包指南](docs/WINDOWS_BUILD_GUIDE.md)
- [Docker使用指南](docs/DOCKER_BUILD_GUIDE.md)
- [项目结构说明](docs/PROJECT_STRUCTURE.md)
- [完整README](docs/README.md)

## 🎯 主要功能

- 🖱️ 鼠标轨迹录制
- ▶️ 轨迹重放
- ✂️ 轨迹裁剪
- 💾 数据保存/加载
- 📊 轨迹可视化

## 🔧 技术栈

- **GUI框架**: PySide6
- **鼠标控制**: pynput
- **数据可视化**: matplotlib
- **打包工具**: PyInstaller

## 📦 打包输出

- `鼠标轨迹录制器.exe` - Windows可执行文件
- `install.bat` - Windows安装脚本
- `README.txt` - 用户使用说明

---

更多详细信息请查看 [docs/](docs/) 目录中的文档。