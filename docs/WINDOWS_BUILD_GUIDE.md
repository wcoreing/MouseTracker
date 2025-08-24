# Windows打包指南

## ⚠️ 重要说明

由于架构限制，**必须在Windows系统上进行打包**才能生成兼容的EXE文件。

## 📋 准备工作

### 系统要求
- Windows 10/11 (64位)
- Python 3.8 或更高版本
- 管理员权限（可选，用于安装）

### 步骤1：安装Python
1. 访问 [Python官网](https://www.python.org/downloads/)
2. 下载并安装Python 3.8+
3. 安装时勾选"Add Python to PATH"

### 步骤2：准备项目文件
将以下文件复制到Windows系统：
- `widget.py` - 主程序
- `launcher.py` - 启动器
- `MouseTracker.spec` - 打包配置
- `build_windows.py` - 打包脚本
- `requirements-build.txt` - 依赖清单
- `version.txt` - 版本信息（可选）

## 🚀 打包步骤

### 方法一：一键打包（推荐）
```cmd
# 1. 打开命令提示符(cmd)
# 2. 进入项目目录
cd C:\path\to\your\project

# 3. 安装依赖
pip install -r requirements-build.txt

# 4. 执行打包
python build_windows.py
```

### 方法二：手动打包
```cmd
# 1. 安装PyInstaller
pip install pyinstaller

# 2. 安装其他依赖
pip install PySide6 pynput matplotlib numpy

# 3. 执行打包
pyinstaller --clean MouseTracker.spec
```

## 📦 打包结果

成功后将在`dist/`目录生成：
- `鼠标轨迹录制器.exe` - Windows可执行文件
- `install.bat` - 安装脚本
- `README.txt` - 使用说明

## 🔧 故障排除

### 问题1：Python未找到
- 确保Python已添加到PATH环境变量
- 重新安装Python并勾选"Add to PATH"

### 问题2：依赖安装失败
```cmd
# 使用国内镜像源
pip install -r requirements-build.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题3：打包失败
1. 确保所有源文件在同一目录
2. 检查Python版本是否兼容
3. 尝试以管理员身份运行命令提示符

### 问题4：生成的EXE无法运行
1. 确保在64位Windows系统上打包
2. 检查是否缺少Visual C++ Redistributable
3. 暂时关闭杀毒软件重试

## 📋 完整文件清单

确保以下文件都在项目目录中：

```
project/
├── widget.py                    # 主程序
├── launcher.py                  # 启动器
├── MouseTracker.spec           # 打包配置
├── build_windows.py            # 打包脚本
├── requirements-build.txt      # 依赖清单
├── version.txt                 # 版本信息
└── README.md                   # 项目说明
```

## 💡 建议

1. **使用虚拟环境**（可选但推荐）：
   ```cmd
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements-build.txt
   python build_windows.py
   ```

2. **网络问题解决**：
   ```cmd
   # 使用清华大学镜像源
   pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
   ```

3. **权限问题**：
   - 以管理员身份运行命令提示符
   - 确保有写入权限到项目目录

---

**注意**：当前在macOS上生成的文件是ARM64架构，无法在Windows x64系统上运行。必须在Windows系统上重新打包。