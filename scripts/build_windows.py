#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
鼠标轨迹录制器 - Windows打包脚本
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

# 路径配置
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parent
BUILD_DIR = PROJECT_ROOT / 'build'
SRC_DIR = PROJECT_ROOT / 'src'
DIST_DIR = PROJECT_ROOT / 'dist'
SPEC_FILE = BUILD_DIR / 'spec' / 'MouseTracker.spec'
REQUIREMENTS_FILE = BUILD_DIR / 'requirements-build.txt'

def check_requirements():
    """检查打包所需的依赖"""
    print("🔍 检查打包环境...")
    
    import sys
    print(f"   Python: {sys.version}")
    print(f"   虚拟环境: {sys.executable}")
    
    required_packages = [
        ('pyinstaller', 'PyInstaller'),
        ('PySide6', 'PySide6'), 
        ('pynput', 'pynput'),
        ('matplotlib', 'matplotlib')
    ]
    
    missing_packages = []
    
    for import_name, display_name in required_packages:
        try:
            if import_name == 'pyinstaller':
                # PyInstaller特殊检查
                import PyInstaller
                version = getattr(PyInstaller, '__version__', 'unknown')
                print(f"   ✅ {display_name} (v{version})")
            elif import_name == 'PySide6':
                import PySide6
                version = getattr(PySide6, '__version__', 'unknown')
                print(f"   ✅ {display_name} (v{version})")
            else:
                module = __import__(import_name)
                version = getattr(module, '__version__', 'unknown')
                print(f"   ✅ {display_name} (v{version})")
        except ImportError as e:
            missing_packages.append((display_name, str(e)))
            print(f"   ❌ {display_name} - {e}")
        except Exception as e:
            print(f"   ⚠️ {display_name} - 导入成功但版本检查失败: {e}")
    
    if missing_packages:
        print("\n📦 需要安装以下依赖包:")
        for package_name, error in missing_packages:
            if package_name == 'PyInstaller':
                print(f"   pip install pyinstaller  # 错误: {error}")
            else:
                print(f"   pip install {package_name}  # 错误: {error}")
        return False
    
    return True

def clean_build():
    """清理之前的构建文件"""
    print("🧹 清理构建文件...")
    
    dirs_to_clean = ['build', 'dist', '__pycache__']
    files_to_clean = ['*.pyc', '*.pyo']
    
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"   🗑️ 删除 {dir_name}/")
    
    # 清理Python缓存文件
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith(('.pyc', '.pyo')):
                os.remove(os.path.join(root, file))

def create_icon():
    """创建应用图标（如果不存在）"""
    icon_path = Path('icon.ico')
    if not icon_path.exists():
        print("💡 未找到icon.ico，将使用默认图标")
        # 这里可以添加创建默认图标的代码
        return False
    return True

def build_executable():
    """构建可执行文件"""
    print("🔨 开始构建Windows可执行文件...")
    
    # 切换到项目根目录
    os.chdir(PROJECT_ROOT)
    
    try:
        # 使用spec文件进行构建
        cmd = ['pyinstaller', '--clean', str(SPEC_FILE)]
        
        print(f"执行命令: {' '.join(cmd)}")
        print(f"spec文件路径: {SPEC_FILE}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ 构建成功！")
            return True
        else:
            print("❌ 构建失败！")
            print("错误输出:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ 构建过程出错: {e}")
        return False

def create_installer_script(exe_name='MouseTracker.exe'):
    """创建安装脚本"""
    exe_name_without_ext = exe_name.replace('.exe', '')
    
    installer_content = f'''@echo off
echo ================================================
echo     鼠标轨迹录制器 - Windows版本安装
echo ================================================
echo.

REM 创建程序目录
if not exist "C:\\Program Files\\MouseTracker" (
    mkdir "C:\\Program Files\\MouseTracker"
)

REM 复制程序文件
copy "{exe_name}" "C:\\Program Files\\MouseTracker\\"
if %errorlevel% neq 0 (
    echo 错误: 无法复制程序文件，请以管理员身份运行此安装程序
    pause
    exit /b 1
)

REM 创建桌面快捷方式
echo 创建桌面快捷方式...
powershell -Command "& {{$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\\Desktop\\鼠标轨迹录制器.lnk'); $Shortcut.TargetPath = 'C:\\Program Files\\MouseTracker\\{exe_name}'; $Shortcut.Save()}}"

REM 创建开始菜单快捷方式
if not exist "%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\MouseTracker" (
    mkdir "%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\MouseTracker"
)
powershell -Command "& {{$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\MouseTracker\\鼠标轨迹录制器.lnk'); $Shortcut.TargetPath = 'C:\\Program Files\\MouseTracker\\{exe_name}'; $Shortcut.Save()}}"

echo.
echo ================================================
echo           安装完成！
echo ================================================
echo 程序已安装到: C:\\Program Files\\MouseTracker\\
echo 桌面快捷方式已创建
echo 开始菜单快捷方式已创建
echo.
echo 现在可以通过桌面快捷方式启动程序
echo ================================================
pause
'''
    
    with open(DIST_DIR / 'install.bat', 'w', encoding='gbk') as f:
        f.write(installer_content)
    
    print(f"📦 已创建安装脚本: {DIST_DIR}/install.bat")

def create_readme(exe_name='MouseTracker.exe'):
    """创建说明文件"""
    readme_content = f'''# 鼠标轨迹录制器 - Windows版本

## 安装说明

### 方法一：直接运行
1. 解压下载的文件
2. 双击 `{exe_name}` 直接运行

### 方法二：安装到系统
1. 以管理员身份运行 `install.bat`
2. 程序将安装到 `C:\\Program Files\\MouseTracker\\`
3. 桌面和开始菜单会创建快捷方式

## 功能说明

### 录制功能
- 点击"录制"按钮开始记录鼠标轨迹
- 支持鼠标移动、点击和滚轮操作的完整录制
- 实时显示录制状态和统计信息

### 重放功能  
- 录制完成后可以点击"重放"按钮
- 支持调整重放速度（0.1x - 5.0x）
- 支持设置循环次数或无限循环
- 支持延迟开始功能

### 轨迹裁剪
- 使用时间线滑块选择要重放的时间段
- 可以精确控制重放的开始和结束时间

### 文件操作
- 支持保存轨迹数据为JSON或CSV格式
- 可以加载之前保存的轨迹数据进行重放

## 注意事项

1. **管理员权限**: 重放功能需要管理员权限才能控制鼠标
2. **安全使用**: 重放会实际控制鼠标，请在安全环境下使用
3. **中断重放**: 重放过程中移动鼠标可以中断重放

## 系统要求

- Windows 7/8/10/11
- .NET Framework 4.5 或更高版本（通常系统已安装）

## 技术支持

如果遇到问题，请检查：
1. 是否以管理员身份运行程序
2. 是否被杀毒软件误报并阻止
3. Windows defender是否阻止了程序运行

## 版本信息

- 版本: 2.0
- 构建时间: 自动生成
- 技术栈: Python + PySide6 + PyInstaller
'''
    
    with open(DIST_DIR / 'README.txt', 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print(f"📄 已创建说明文件: {DIST_DIR}/README.txt")

def package_final():
    """最终打包"""
    print("📦 创建最终发布包...")
    
    dist_path = DIST_DIR
    if not dist_path.exists():
        print("❌ dist目录不存在")
        return False
    
    # 查找可执行文件（可能是英文名或中文名）
    possible_exe_names = [
        'MouseTracker.exe',
        'MouseTracker',
        '鼠标轨迹录制器.exe', 
        '鼠标轨迹录制器'
    ]
    
    exe_path = None
    for exe_name in possible_exe_names:
        test_path = dist_path / exe_name
        if test_path.exists():
            exe_path = test_path
            break
    
    if exe_path is None:
        print("❌ 找不到可执行文件")
        print("   查找的文件名:")
        for name in possible_exe_names:
            print(f"   - {name}")
        print("\n   实际存在的文件:")
        for item in dist_path.iterdir():
            print(f"   - {item.name} ({'文件' if item.is_file() else '目录'})")
        return False
    
    print(f"✅ 找到可执行文件: {exe_path.name}")
    
    # 更新安装脚本以使用正确的文件名
    actual_exe_name = exe_path.name
    create_installer_script(actual_exe_name)
    create_readme(actual_exe_name)
    
    # 显示文件大小信息
    exe_size = exe_path.stat().st_size / (1024 * 1024)  # MB
    print(f"📊 可执行文件大小: {exe_size:.1f} MB")
    
    print("\n🎉 打包完成！")
    print("=" * 50)
    print("生成的文件:")
    print(f"   📱 可执行文件: {exe_path}")
    print(f"   🔧 安装脚本: {dist_path}/install.bat") 
    print(f"   📄 说明文件: {dist_path}/README.txt")
    print("=" * 50)
    print("\n使用说明:")
    print("1. 将 dist/ 目录中的所有文件复制到Windows系统")
    print(f"2. 双击 {actual_exe_name} 直接运行")
    print("3. 或以管理员身份运行 install.bat 进行系统安装")
    
    return True

def main():
    """主函数"""
    print("=" * 60)
    print("🖱️  鼠标轨迹录制器 - Windows打包工具")
    print("=" * 60)
    
    # 检查环境
    if not check_requirements():
        print("\n❌ 环境检查失败，请先安装缺失的依赖包")
        return
    
    print("\n✅ 环境检查通过")
    
    # 清理构建文件
    clean_build()
    
    # 检查图标
    create_icon()
    
    # 构建可执行文件
    if not build_executable():
        print("\n❌ 构建失败")
        return
    
    # 最终打包
    if package_final():
        print("\n🚀 打包流程完成！")
    else:
        print("\n❌ 最终打包失败")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️ 用户中断了打包过程")
    except Exception as e:
        print(f"\n❌ 打包过程出错: {e}")
        import traceback
        traceback.print_exc()