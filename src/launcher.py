#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
鼠标轨迹录制器 - Windows启动器
确保程序在Windows上正常运行的启动脚本
"""

import sys
import os
import locale
from pathlib import Path

def setup_windows_environment():
    """设置Windows环境"""
    try:
        # 设置控制台编码为UTF-8（Windows特有）
        if sys.platform.startswith('win'):
            import ctypes
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleOutputCP(65001)  # UTF-8
            
        # 设置默认编码
        if hasattr(sys, 'set_int_max_str_digits'):
            sys.set_int_max_str_digits(0)
            
        # 设置环境变量确保中文显示
        os.environ['PYTHONIOENCODING'] = 'utf-8'
        
        # 设置matplotlib后端
        os.environ['MPLBACKEND'] = 'Qt5Agg'
        
    except Exception as e:
        print(f"环境设置警告: {e}")

def check_dependencies():
    """检查关键依赖"""
    critical_modules = ['PySide6', 'pynput']
    missing = []
    
    for module in critical_modules:
        try:
            __import__(module)
        except ImportError:
            missing.append(module)
    
    if missing:
        error_msg = f"缺少关键依赖: {', '.join(missing)}\n请运行: pip install {' '.join(missing)}"
        print(error_msg)
        
        # 在Windows上显示错误对话框
        if sys.platform.startswith('win'):
            try:
                import ctypes
                ctypes.windll.user32.MessageBoxW(0, error_msg, "依赖错误", 0x10)
            except:
                pass
        
        return False
    
    return True

def main():
    """主启动函数"""
    try:
        # 设置Windows环境
        setup_windows_environment()
        
        # 检查依赖
        if not check_dependencies():
            input("按回车键退出...")
            return
        
        # 导入并启动主程序
        from widget import main as widget_main
        widget_main()
        
    except ImportError as e:
        error_msg = f"导入错误: {e}\n请确保所有依赖都已正确安装"
        print(error_msg)
        
        # 在Windows上显示错误对话框
        if sys.platform.startswith('win'):
            try:
                import ctypes
                ctypes.windll.user32.MessageBoxW(0, error_msg, "导入错误", 0x10)
            except:
                pass
        
        input("按回车键退出...")
        
    except Exception as e:
        error_msg = f"程序启动失败: {e}"
        print(error_msg)
        
        # 显示详细错误信息
        import traceback
        traceback.print_exc()
        
        # 在Windows上显示错误对话框
        if sys.platform.startswith('win'):
            try:
                import ctypes
                ctypes.windll.user32.MessageBoxW(0, error_msg, "启动错误", 0x10)
            except:
                pass
        
        input("按回车键退出...")

if __name__ == "__main__":
    main()