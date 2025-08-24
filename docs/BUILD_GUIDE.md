# 鼠标轨迹录制器 - Windows打包说明

## 📦 打包流程

### 方法一：一键打包（推荐）

**在Windows系统上执行以下步骤：**

1. **准备环境**
   ```bash
   # 确保已安装Python 3.8+
   python --version
   
   # 安装打包依赖
   pip install -r requirements-build.txt
   ```

2. **执行打包**
   ```bash
   # 运行一键打包脚本
   build.bat
   ```

3. **获取成果**
   - 打包完成后，在 `dist/` 目录中找到可执行文件
   - 文件名：`鼠标轨迹录制器.exe`

### 方法二：手动打包

1. **安装PyInstaller**
   ```bash
   pip install pyinstaller
   ```

2. **执行打包命令**
   ```bash
   pyinstaller --clean MouseTracker.spec
   ```

3. **运行后处理脚本**
   ```bash
   python build_windows.py
   ```

## 🎯 打包结果

打包成功后，`dist/` 目录包含：

- `鼠标轨迹录制器.exe` - 主程序（约50-80MB）
- `install.bat` - 系统安装脚本
- `README.txt` - 使用说明文档

## ⚙️ 技术详情

### 依赖包含
- **PySide6** - GUI框架
- **pynput** - 鼠标键盘控制
- **matplotlib** - 轨迹可视化
- **numpy** - 数学计算

### 打包特性
- **单文件打包** - 所有依赖打包在一个exe中
- **无控制台** - GUI应用，不显示命令行窗口
- **中文支持** - 完整的中文界面支持
- **版本信息** - 包含完整的文件版本信息

### Windows兼容性
- **支持系统**: Windows 7/8/10/11
- **架构支持**: x64（主要）, x86（兼容）
- **权限要求**: 重放功能需要管理员权限

## 🚀 分发建议

### 文件分发
1. 将整个 `dist/` 目录打包为ZIP
2. 提供以下文件：
   - `鼠标轨迹录制器.exe`
   - `install.bat`
   - `README.txt`

### 用户安装指导
1. **简单使用**：直接双击 `鼠标轨迹录制器.exe`
2. **系统安装**：以管理员身份运行 `install.bat`

### 注意事项
- 首次运行可能被Windows Defender标记，需要允许运行
- 重放功能需要管理员权限
- 某些杀毒软件可能误报，需要添加信任

## 🔧 问题排查

### 常见问题

1. **打包失败**
   - 检查Python版本（需要3.8+）
   - 确保所有依赖都已安装
   - 清理 `build/` 和 `dist/` 目录后重试

2. **可执行文件无法运行**
   - 检查是否缺少VC++ Redistributable
   - 尝试以管理员身份运行
   - 检查Windows Defender/杀毒软件设置

3. **中文显示异常**
   - 确保Windows系统区域设置正确
   - 尝试修改系统编码为UTF-8

### 调试模式
如需调试，修改 `MouseTracker.spec` 文件：
```python
console=True,  # 显示控制台窗口
debug=True,    # 启用调试模式
```

## 📈 性能优化

### 减小文件大小
- 移除不需要的matplotlib后端
- 排除tkinter等不必要的模块
- 使用UPX压缩（已启用）

### 启动速度优化
- 使用启动器延迟导入大型模块
- 优化字体检测逻辑
- 减少启动时的初始化操作

## 🔐 代码签名（可选）

为了避免Windows安全警告，可以考虑：
1. 申请代码签名证书
2. 使用 `signtool` 签名exe文件
3. 提交到Microsoft SmartScreen信誉系统

---

**版本**: 2.0.0  
**构建日期**: 2024年
**技术支持**: 参见README.txt文档