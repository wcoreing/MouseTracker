#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
鼠标轨迹录制软件 - Qt版本
支持Windows、macOS、Linux
"""

import sys
import threading
import time
import json
import csv
from datetime import datetime
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QLabel, QLineEdit, QCheckBox, QGroupBox,
    QFileDialog, QMessageBox, QProgressBar, QTextEdit,
    QSpinBox, QDoubleSpinBox, QFrame, QSlider, QSplitter, QScrollArea
)
from PySide6.QtCore import QTimer, QThread, Signal, Qt, QMutex
from PySide6.QtGui import QFont, QPalette, QColor

# 尝试导入matplotlib用于轨迹预览
try:
    import matplotlib
    matplotlib.use('Qt5Agg')  # 设置Qt后端
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
    from matplotlib.figure import Figure
    import numpy as np
    
    # 设置中文字体支持
    import matplotlib.font_manager as fm
    
    # 动态查找系统中可用的中文字体
    try:
        # 获取所有可用字体
        font_list = [f.name for f in fm.fontManager.ttflist]
        print(f"系统中有 {len(font_list)} 个字体")
        
        # 尝试不同的中文字体
        chinese_fonts = [
            'SimHei', 'Microsoft YaHei', 'PingFang SC', 'Hiragino Sans GB', 
            'STHeiti', 'Arial Unicode MS', 'WenQuanYi Micro Hei', 
            'Noto Sans CJK SC', 'Source Han Sans SC'
        ]
        
        found_font = None
        for font_name in chinese_fonts:
            if font_name in font_list:
                found_font = font_name
                print(f"找到中文字体: {font_name}")
                break
            else:
                # 检查部分匹配
                partial_matches = [f for f in font_list if font_name.lower() in f.lower() or f.lower() in font_name.lower()]
                if partial_matches:
                    found_font = partial_matches[0]
                    print(f"找到相似字体: {found_font}")
                    break
        
        if found_font:
            plt.rcParams['font.sans-serif'] = [found_font, 'DejaVu Sans']
            print(f"使用字体: {found_font}")
        else:
            # 如果找不到中文字体，使用默认字体
            plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
            print("未找到中文字体，使用默认字体")
        
        plt.rcParams['axes.unicode_minus'] = False
        print("中文字体设置完成")
        
    except Exception as e:
        print(f"中文字体设置失败: {e}")
        plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
    
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("警告: matplotlib库未安装，轨迹预览功能将不可用")

# 尝试导入依赖库
try:
    from pynput import mouse
    from pynput.mouse import Button, Listener
    PYNPUT_AVAILABLE = True
except ImportError:
    PYNPUT_AVAILABLE = False
    print("警告: pynput库未安装，请运行: pip install pynput")
    # 为了避免语法错误，提供空的替代
    class mouse:
        class Controller:
            def __init__(self): pass
            @property
            def position(self): return (0, 0)
            @position.setter
            def position(self, value): pass
        class Listener:
            def __init__(self, on_move=None, on_click=None): pass
            def start(self): pass
            def stop(self): pass
            def join(self): pass
    
    class Button:
        left = "left"
        right = "right"
        middle = "middle"


class TrajectoryPreviewWidget(QWidget):
    """轨迹预览组件"""
    
    def __init__(self):
        super().__init__()
        self.mouse_data = []
        self.start_time = 0.0
        self.end_time = 0.0
        
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        if MATPLOTLIB_AVAILABLE:
            # 创建 matplotlib 图形 - 长方形设计，占满容器
            self.figure = Figure(figsize=(4.0, 2.0), dpi=100, facecolor='white')
            self.canvas = FigureCanvas(self.figure)
            # 不设置固定尺寸，让画布占满容器
            self.canvas.setMinimumHeight(120)
            self.canvas.setMaximumHeight(150)
            layout.addWidget(self.canvas)
            
            # 创建轴
            self.ax = self.figure.add_subplot(111)
            
            # 使用中文标签，调整字体大小适应更小的图形
            self.ax.set_title('鼠标轨迹预览', fontsize=11, fontweight='bold')
            self.ax.set_xlabel('X 坐标 (像素)', fontsize=8, labelpad=2)
            self.ax.set_ylabel('Y 坐标 (像素)', fontsize=8, labelpad=2)
            self.ax.grid(True, alpha=0.3)
            
            # 初始化时就应用边距调整，确保标题和标签不被遮挡
            self.figure.subplots_adjust(left=0.15, bottom=0.25, right=0.55, top=0.80)
            self.canvas.draw()
            
        else:
            # 如果 matplotlib 不可用，显示提示
            no_preview_label = QLabel("轨迹预览不可用\n\n请安装 matplotlib:\npip install matplotlib")
            no_preview_label.setAlignment(Qt.AlignCenter)
            no_preview_label.setStyleSheet("color: #7f8c8d; font-size: 12px; padding: 50px;")
            layout.addWidget(no_preview_label)
    
    def update_trajectory(self, mouse_data, start_time=None, end_time=None):
        """更新轨迹数据和显示范围"""
        if not MATPLOTLIB_AVAILABLE or not mouse_data:
            return
        
        self.mouse_data = mouse_data
        self.start_time = start_time if start_time is not None else 0.0
        self.end_time = end_time if end_time is not None else (mouse_data[-1]['timestamp'] if mouse_data else 0.0)
        
        self.plot_trajectory()
    
    def plot_trajectory(self):
        """绘制轨迹"""
        if not MATPLOTLIB_AVAILABLE or not self.mouse_data:
            return
        
        self.ax.clear()
        
        # 过滤数据：只显示选定时间范围内的数据
        filtered_data = [
            d for d in self.mouse_data 
            if self.start_time <= d['timestamp'] <= self.end_time and d['event'] == 'move'
        ]
        
        click_data = [
            d for d in self.mouse_data 
            if self.start_time <= d['timestamp'] <= self.end_time and 'click' in d['event'] and 'pressed' in d['event']
        ]
        
        # 过滤滚轮事件
        scroll_data = [
            d for d in self.mouse_data 
            if self.start_time <= d['timestamp'] <= self.end_time and 'scroll' in d['event']
        ]
        
        if not filtered_data:
            self.ax.text(0.5, 0.5, '没有轨迹数据', 
                        transform=self.ax.transAxes, ha='center', va='center',
                        fontsize=12, color='#7f8c8d')
            self.canvas.draw()
            return
        
        # 提取坐标
        x_coords = [d['x'] for d in filtered_data]
        y_coords = [d['y'] for d in filtered_data]
        
        # 绘制轨迹线（按时间从蓝到红渐变）
        if len(x_coords) > 1:
            for i in range(len(x_coords) - 1):
                # 计算颜色渐变
                progress = i / (len(x_coords) - 1)
                color = plt.cm.viridis(progress)
                
                self.ax.plot([x_coords[i], x_coords[i+1]], [y_coords[i], y_coords[i+1]], 
                           color=color, linewidth=1.8, alpha=0.8)
        
        # 绘制起始点
        if x_coords:
            self.ax.scatter(x_coords[0], y_coords[0], color='green', s=60, marker='o', 
                          label='起始点', zorder=5, edgecolors='white', linewidth=1.5)
        
        # 绘制结束点
        if len(x_coords) > 1:
            self.ax.scatter(x_coords[-1], y_coords[-1], color='red', s=60, marker='s', 
                          label='结束点', zorder=5, edgecolors='white', linewidth=1.5)
        
        # 绘制点击位置
        if click_data:
            click_x = [d['x'] for d in click_data]
            click_y = [d['y'] for d in click_data]
            self.ax.scatter(click_x, click_y, color='orange', s=45, marker='x', 
                          label=f'点击位置 ({len(click_data)})', zorder=6, linewidth=2)
        
        # 绘制滚轮位置
        if scroll_data:
            scroll_x = [d['x'] for d in scroll_data]
            scroll_y = [d['y'] for d in scroll_data]
            
            # 分类滚轮事件
            scroll_up = [d for d in scroll_data if 'up' in d['event']]
            scroll_down = [d for d in scroll_data if 'down' in d['event']]
            scroll_h = [d for d in scroll_data if 'scroll_h' in d['event']]
            
            # 绘制向上滚轮
            if scroll_up:
                up_x = [d['x'] for d in scroll_up]
                up_y = [d['y'] for d in scroll_up]
                self.ax.scatter(up_x, up_y, color='blue', s=35, marker='^', 
                              label=f'向上滚轮 ({len(scroll_up)})', zorder=7, 
                              edgecolors='white', linewidth=1)
            
            # 绘制向下滚轮
            if scroll_down:
                down_x = [d['x'] for d in scroll_down]
                down_y = [d['y'] for d in scroll_down]
                self.ax.scatter(down_x, down_y, color='purple', s=35, marker='v', 
                              label=f'向下滚轮 ({len(scroll_down)})', zorder=7, 
                              edgecolors='white', linewidth=1)
            
            # 绘制水平滚轮
            if scroll_h:
                h_x = [d['x'] for d in scroll_h]
                h_y = [d['y'] for d in scroll_h]
                self.ax.scatter(h_x, h_y, color='cyan', s=35, marker='<>', 
                              label=f'水平滚轮 ({len(scroll_h)})', zorder=7, 
                              edgecolors='white', linewidth=1)
        
        # 设置坐标轴
        self.ax.set_xlabel('X 坐标 (像素)', fontsize=6, labelpad=2)
        self.ax.set_ylabel('Y 坐标 (像素)', fontsize=6, labelpad=2)
        
        # 设置刻度标签字体大小
        self.ax.tick_params(axis='both', which='major', labelsize=6)
        self.ax.set_title(f'轨迹预览 ({self.start_time:.1f}s - {self.end_time:.1f}s)', 
                         fontsize=11, fontweight='bold')
        
        # 反转Y轴（因为屏幕坐标系统原点在左上角）
        self.ax.invert_yaxis()
        
        # 显示网格和图例（将图例放在图形外边）
        self.ax.grid(True, alpha=0.3)
        if x_coords or click_data or scroll_data:
            # 将图例放在图形右侧外边，避免遮挡轨迹
            self.ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=6)
        
        # 调整布局：进一步增加边距，确保所有文字都完全可见
        self.figure.subplots_adjust(left=0.15, bottom=0.25, right=0.55, top=0.80)
        self.canvas.draw()


class TimelineWidget(QWidget):
    """时间线裁剪组件"""
    time_range_changed = Signal(float, float)  # 发送时间范围变化信号
    
    def __init__(self):
        super().__init__()
        self.total_duration = 0.0
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # 标题
        title_label = QLabel("轨迹时间线裁剪")
        title_label.setStyleSheet("font-weight: bold; font-size: 12px; color: #2c3e50; margin: 5px;")
        layout.addWidget(title_label)
        
        # 时间范围显示
        time_info_layout = QHBoxLayout()
        
        self.start_time_label = QLabel("开始: 0.0s")
        self.start_time_label.setStyleSheet("font-size: 10px; color: #27ae60;")
        time_info_layout.addWidget(self.start_time_label)
        
        time_info_layout.addStretch()
        
        self.duration_label = QLabel("总时长: 0.0s")
        self.duration_label.setStyleSheet("font-size: 10px; color: #3498db;")
        time_info_layout.addWidget(self.duration_label)
        
        time_info_layout.addStretch()
        
        self.end_time_label = QLabel("结束: 0.0s")
        self.end_time_label.setStyleSheet("font-size: 10px; color: #e74c3c;")
        time_info_layout.addWidget(self.end_time_label)
        
        layout.addLayout(time_info_layout)
        
        # 双滑块布局
        slider_layout = QVBoxLayout()
        
        # 开始时间滑块
        start_label = QLabel("开始时间:")
        start_label.setStyleSheet("font-size: 10px; color: #2c3e50;")
        slider_layout.addWidget(start_label)
        
        self.start_slider = QSlider(Qt.Horizontal)
        self.start_slider.setRange(0, 1000)  # 0-100%
        self.start_slider.setValue(0)
        self.start_slider.valueChanged.connect(self.on_start_time_changed)
        slider_layout.addWidget(self.start_slider)
        
        # 结束时间滑块
        end_label = QLabel("结束时间:")
        end_label.setStyleSheet("font-size: 10px; color: #2c3e50; margin-top: 10px;")
        slider_layout.addWidget(end_label)
        
        self.end_slider = QSlider(Qt.Horizontal)
        self.end_slider.setRange(0, 1000)  # 0-100%
        self.end_slider.setValue(1000)
        self.end_slider.valueChanged.connect(self.on_end_time_changed)
        slider_layout.addWidget(self.end_slider)
        
        layout.addLayout(slider_layout)
    
    def set_duration(self, duration):
        """设置总时长"""
        self.total_duration = duration
        self.update_labels()
    
    def on_start_time_changed(self):
        """开始时间改变"""
        start_percent = self.start_slider.value() / 1000.0
        end_percent = self.end_slider.value() / 1000.0
        
        # 确保开始时间不超过结束时间
        if start_percent >= end_percent:
            self.start_slider.setValue(int(end_percent * 1000) - 10)
        
        self.update_labels()
        self.emit_time_range()
    
    def on_end_time_changed(self):
        """结束时间改变"""
        start_percent = self.start_slider.value() / 1000.0
        end_percent = self.end_slider.value() / 1000.0
        
        # 确保结束时间不小于开始时间
        if end_percent <= start_percent:
            self.end_slider.setValue(int(start_percent * 1000) + 10)
        
        self.update_labels()
        self.emit_time_range()
    
    def update_labels(self):
        """更新标签显示"""
        start_time = (self.start_slider.value() / 1000.0) * self.total_duration
        end_time = (self.end_slider.value() / 1000.0) * self.total_duration
        selected_duration = end_time - start_time
        
        self.start_time_label.setText(f"开始: {start_time:.1f}s")
        self.end_time_label.setText(f"结束: {end_time:.1f}s")
        self.duration_label.setText(f"选中: {selected_duration:.1f}s")
    
    def emit_time_range(self):
        """发送时间范围变化信号"""
        start_time = (self.start_slider.value() / 1000.0) * self.total_duration
        end_time = (self.end_slider.value() / 1000.0) * self.total_duration
        self.time_range_changed.emit(start_time, end_time)
    
    def get_time_range(self):
        """获取当前时间范围"""
        start_time = (self.start_slider.value() / 1000.0) * self.total_duration
        end_time = (self.end_slider.value() / 1000.0) * self.total_duration
        return start_time, end_time


class MouseRecorderThread(QThread):
    """鼠标录制线程"""
    data_updated = Signal(dict)  # 发送新的数据点
    
    def __init__(self):
        super().__init__()
        self.is_recording = False
        self.start_time = None
        self.listener = None
        self.mouse_data = []
        self.mutex = QMutex()
    
    def start_recording(self):
        self.is_recording = True
        self.start_time = time.time()
        self.mouse_data = []
        self.start()
    
    def stop_recording(self):
        self.is_recording = False
        if self.listener:
            self.listener.stop()
        self.wait()
    
    def on_mouse_move(self, x, y):
        if self.is_recording and self.start_time:
            current_time = time.time() - self.start_time
            data_point = {
                'timestamp': round(current_time, 3),
                'x': x,
                'y': y,
                'event': 'move'
            }
            self.mutex.lock()
            self.mouse_data.append(data_point)
            self.mutex.unlock()
            self.data_updated.emit(data_point)
    
    def on_mouse_click(self, x, y, button, pressed):
        if self.is_recording and self.start_time:
            current_time = time.time() - self.start_time
            event_type = f'click_{button.name}_{"pressed" if pressed else "released"}'
            data_point = {
                'timestamp': round(current_time, 3),
                'x': x,
                'y': y,
                'event': event_type
            }
            self.mutex.lock()
            self.mouse_data.append(data_point)
            self.mutex.unlock()
            self.data_updated.emit(data_point)
    
    def on_mouse_scroll(self, x, y, dx, dy):
        """处理鼠标滚轮事件"""
        print(f"🔍 滚轮事件被触发: x={x}, y={y}, dx={dx}, dy={dy}, 录制状态={self.is_recording}")
        
        if self.is_recording and self.start_time:
            current_time = time.time() - self.start_time
            # 记录滚轮方向和滚动量
            scroll_direction = 'up' if dy > 0 else 'down' if dy < 0 else 'none'
            scroll_amount = abs(dy)
            
            # 水平滚轮支持
            h_scroll_direction = 'right' if dx > 0 else 'left' if dx < 0 else 'none'
            h_scroll_amount = abs(dx)
            
            # 记录垂直滚轮事件
            if dy != 0:
                data_point = {
                    'timestamp': round(current_time, 3),
                    'x': x,
                    'y': y,
                    'event': f'scroll_{scroll_direction}',
                    'scroll_amount': scroll_amount
                }
                print(f"✅ 记录垂直滚轮: {data_point}")
                self.mutex.lock()
                self.mouse_data.append(data_point)
                self.mutex.unlock()
                self.data_updated.emit(data_point)
            
            # 记录水平滚轮事件（如果支持）
            if dx != 0:
                data_point = {
                    'timestamp': round(current_time, 3),
                    'x': x,
                    'y': y,
                    'event': f'scroll_h_{h_scroll_direction}',
                    'scroll_amount': h_scroll_amount
                }
                print(f"✅ 记录水平滚轮: {data_point}")
                self.mutex.lock()
                self.mouse_data.append(data_point)
                self.mutex.unlock()
                self.data_updated.emit(data_point)
    
    def run(self):
        if not PYNPUT_AVAILABLE:
            return
        
        self.listener = mouse.Listener(
            on_move=self.on_mouse_move,
            on_click=self.on_mouse_click,
            on_scroll=self.on_mouse_scroll
        )
        self.listener.start()
        self.listener.join()


class MouseReplayThread(QThread):
    """鼠标重放线程"""
    progress_updated = Signal(int, int)  # 当前进度, 总进度
    loop_updated = Signal(int, int)  # 当前循环, 总循环
    replay_finished = Signal()
    user_intervention_detected = Signal(str)  # 新增：检测到用户干预信号
    
    def __init__(self, mouse_data):
        super().__init__()
        self.mouse_data = mouse_data
        self.is_replaying = False
        self.replay_speed = 1.0
        self.loop_count = 1
        self.infinite_loop = False
        self.start_delay = 0.0
        self.start_time_filter = None
        self.end_time_filter = None
        
        # 人为干预检测参数
        self.intervention_threshold = 30  # 鼠标移动阈值（像素）
        self.last_program_position = None
        self.program_control_flag = False  # 标记程序是否正在控制鼠标
    
    def start_replay(self, speed=1.0, loops=1, infinite=False, delay=0.0, start_time=None, end_time=None):
        self.replay_speed = speed
        self.loop_count = loops
        self.infinite_loop = infinite
        self.start_delay = delay
        self.start_time_filter = start_time
        self.end_time_filter = end_time
        self.is_replaying = True
        self.start()
    
    def stop_replay(self):
        self.is_replaying = False
        self.wait()
    
    def run(self):
        if not PYNPUT_AVAILABLE or not self.mouse_data:
            return
        
        try:
            # 延迟开始
            if self.start_delay > 0:
                time.sleep(self.start_delay)
            
            mouse_controller = mouse.Controller()
            all_events = sorted(self.mouse_data, key=lambda x: x['timestamp'])
            
            # 根据时间范围过滤事件
            if self.start_time_filter is not None and self.end_time_filter is not None:
                filtered_events = [
                    event for event in all_events 
                    if self.start_time_filter <= event['timestamp'] <= self.end_time_filter
                ]
                print(f"轨迹裁剪: 从 {len(all_events)} 个事件裁剪到 {len(filtered_events)} 个事件")
                print(f"时间范围: {self.start_time_filter:.1f}s - {self.end_time_filter:.1f}s")
                all_events = filtered_events
            
            if not all_events:
                print("警告: 没有可重放的事件")
                self.replay_finished.emit()
                return
            
            # 记录重放开始时的鼠标位置
            initial_position = mouse_controller.position
            self.last_program_position = initial_position
            print(f"📍 重放开始位置: {initial_position}")
            
            current_loop = 0
            while self.is_replaying:
                if not self.infinite_loop and current_loop >= self.loop_count:
                    break
                
                self.loop_updated.emit(current_loop + 1, self.loop_count if not self.infinite_loop else 0)
                
                # 调整时间戳，使裁剪后的轨迹从0开始
                if all_events:
                    base_timestamp = all_events[0]['timestamp']
                else:
                    base_timestamp = 0
                
                last_timestamp = 0
                for i, event in enumerate(all_events):
                    if not self.is_replaying:
                        break
                    
                    # 检查用户干预（每20个事件检查一次以提高性能并减少误判）
                    if i % 20 == 0 and not self.check_user_intervention(mouse_controller):
                        return  # 检测到干预，终止重放
                    
                    # 计算等待时间（相对于基准时间）
                    current_timestamp = event['timestamp'] - base_timestamp
                    wait_time = (current_timestamp - last_timestamp) / self.replay_speed
                    
                    if wait_time > 0:
                        time.sleep(wait_time)
                    
                    # 标记程序开始控制鼠标
                    self.program_control_flag = True
                    
                    # 执行鼠标操作
                    if event['event'] == 'move':
                        target_pos = (event['x'], event['y'])
                        mouse_controller.position = target_pos
                        self.last_program_position = target_pos
                    elif 'click' in event['event']:
                        parts = event['event'].split('_')
                        if len(parts) >= 3:
                            button_name = parts[1]
                            action = parts[2]
                            
                            target_pos = (event['x'], event['y'])
                            mouse_controller.position = target_pos
                            self.last_program_position = target_pos
                            
                            if button_name == 'left':
                                button = Button.left
                            elif button_name == 'right':
                                button = Button.right
                            elif button_name == 'middle':
                                button = Button.middle
                            else:
                                continue
                            
                            if action == 'pressed':
                                mouse_controller.press(button)
                            elif action == 'released':
                                mouse_controller.release(button)
                    elif 'scroll' in event['event']:
                        # 处理滚轮事件重放
                        print(f"🔄 重放滚轮事件: {event}")
                        target_pos = (event['x'], event['y'])
                        mouse_controller.position = target_pos
                        self.last_program_position = target_pos
                        
                        # 短暂等待确保鼠标移动完成
                        time.sleep(0.05)
                        
                        scroll_amount = event.get('scroll_amount', 1)
                        print(f"📍 移动到滚轮位置: {target_pos}, 滚动量: {scroll_amount}")
                        
                        # 改进的滚轮策略：使用多次小幅度滚动来模拟真实滚轮
                        if event['event'].startswith('scroll_h_'):
                            # 水平滚轮
                            if 'right' in event['event']:
                                print(f"➡️ 执行水平向右滚轮: {scroll_amount}")
                                # 分步执行滚轮操作
                                for i in range(max(1, scroll_amount // 3)):
                                    mouse_controller.scroll(3, 0)
                                    time.sleep(0.02)
                                # 剩余的滚动量
                                remaining = scroll_amount % 3
                                if remaining > 0:
                                    mouse_controller.scroll(remaining, 0)
                            elif 'left' in event['event']:
                                print(f"⬅️ 执行水平向左滚轮: {scroll_amount}")
                                for i in range(max(1, scroll_amount // 3)):
                                    mouse_controller.scroll(-3, 0)
                                    time.sleep(0.02)
                                remaining = scroll_amount % 3
                                if remaining > 0:
                                    mouse_controller.scroll(-remaining, 0)
                        else:
                            # 垂直滚轮 - 使用改进的分步策略
                            if 'up' in event['event']:
                                print(f"⬆️ 执行垂直向上滚轮: {scroll_amount}")
                                # 将大的滚动量分解为多个小步骤
                                if scroll_amount > 5:
                                    # 大滚动量：分为多次小滚动
                                    for i in range(scroll_amount // 3):
                                        mouse_controller.scroll(0, 3)
                                        time.sleep(0.03)  # 略微延迟
                                    # 剩余部分
                                    remaining = scroll_amount % 3
                                    if remaining > 0:
                                        mouse_controller.scroll(0, remaining)
                                        time.sleep(0.02)
                                else:
                                    # 小滚动量：直接执行
                                    mouse_controller.scroll(0, scroll_amount)
                                    time.sleep(0.05)
                            elif 'down' in event['event']:
                                print(f"⬇️ 执行垂直向下滚轮: {scroll_amount}")
                                # 同样的分步策略应用于向下滚动
                                if scroll_amount > 5:
                                    for i in range(scroll_amount // 3):
                                        mouse_controller.scroll(0, -3)
                                        time.sleep(0.03)
                                    remaining = scroll_amount % 3
                                    if remaining > 0:
                                        mouse_controller.scroll(0, -remaining)
                                        time.sleep(0.02)
                                else:
                                    mouse_controller.scroll(0, -scroll_amount)
                                    time.sleep(0.05)
                        
                        # 滚轮事件后的额外延迟，确保效果生效
                        time.sleep(0.1)
                        print(f"✅ 滚轮事件重放完成")
                    
                    # 标记程序控制结束，并立即更新当前位置
                    self.last_program_position = mouse_controller.position
                    self.program_control_flag = False
                    
                    last_timestamp = current_timestamp
                    self.progress_updated.emit(i + 1, len(all_events))
                
                current_loop += 1
                
                if not self.infinite_loop and current_loop >= self.loop_count:
                    break
                
                # 循环间隔
                if self.is_replaying:
                    time.sleep(0.5)
            
            self.replay_finished.emit()
            
        except Exception as e:
            print(f"重放线程出错: {e}")
    
    def check_user_intervention(self, mouse_controller):
        """检查用户是否干预鼠标移动"""
        try:
            # 如果程序正在控制鼠标，跳过检测
            if self.program_control_flag:
                return True
            
            current_position = mouse_controller.position
            
            # 如果没有上次位置记录，初始化
            if self.last_program_position is None:
                self.last_program_position = current_position
                return True
            
            # 计算鼠标移动距离
            dx = current_position[0] - self.last_program_position[0]
            dy = current_position[1] - self.last_program_position[1]
            distance = (dx * dx + dy * dy) ** 0.5
            
            # 增加容错性：只有在距离明显超过阈值时才认为是用户干预
            threshold = self.intervention_threshold * 1.5  # 增加容错
            if distance > threshold:
                # 再次检查，防止误判
                import time
                time.sleep(0.05)  # 等待短时间
                new_position = mouse_controller.position
                new_dx = new_position[0] - current_position[0]
                new_dy = new_position[1] - current_position[1]
                new_distance = (new_dx * new_dx + new_dy * new_dy) ** 0.5
                
                # 如果鼠标继续移动，可能是用户干预
                if new_distance > 10:  # 又移动了10像素以上
                    intervention_msg = f"检测到用户干预！\n\n鼠标从 ({self.last_program_position[0]:.0f}, {self.last_program_position[1]:.0f}) 移动到 ({current_position[0]:.0f}, {current_position[1]:.0f})\n移动距离: {distance:.0f} 像素 (阈值: {self.intervention_threshold} 像素)\n\n重放已自动终止。"
                    print(f"⚠️  {intervention_msg}")
                    self.user_intervention_detected.emit(intervention_msg)
                    self.is_replaying = False
                    return False
                else:
                    # 可能是程序控制的移动，更新位置
                    self.last_program_position = current_position
                    return True
            
            return True
            
        except Exception as e:
            print(f"检查用户干预时出错: {e}")
            return True  # 出错时继续重放


class Widget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("鼠标轨迹录制器 - Qt版本")
        
        # 设置窗口尺寸和位置 - 紧凑型尺寸（右边栏缩小50%）
        self.setMinimumSize(650, 500)
        self.resize(700, 600)
        
        # 数据存储
        self.mouse_data = []
        self.is_recording = False
        self.is_replaying = False
        
        # 线程
        self.recorder_thread = None
        self.replay_thread = None
        
        # 检查依赖
        if not self.check_dependencies():
            return
        
        # 创建界面
        self.create_widgets()
        self.setup_connections()
        
        # 定时器用于更新统计信息
        self.stats_timer = QTimer()
        self.stats_timer.timeout.connect(self.update_stats)
        self.stats_timer.start(500)  # 每500ms更新一次
        
        # 确保界面正常显示
        self.show()
        self.raise_()
        self.activateWindow()
    
    def check_dependencies(self):
        """检查必要的依赖库"""
        if not PYNPUT_AVAILABLE:
            QMessageBox.critical(self, "依赖库缺失", 
                "缺少 pynput 库！\n\n请运行以下命令安装:\npip install pynput")
            return False
        return True
    
    def create_widgets(self):
        """创建界面组件"""
        # 主布局：使用三栏分割器
        main_splitter = QSplitter(Qt.Horizontal)
        main_layout = QHBoxLayout(self)
        main_layout.addWidget(main_splitter)
        
        # 左侧控制面板
        left_panel_content = QWidget()
        left_panel_content.setMinimumWidth(260)
        control_layout = QVBoxLayout(left_panel_content)
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidget(left_panel_content)
        scroll_area.setWidgetResizable(True)
        scroll_area.setMinimumWidth(260)
        scroll_area.setMaximumWidth(280)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        # 标题
        title_label = QLabel("鼠标轨迹录制器")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50; text-align: center; margin: 5px;")
        title_label.setAlignment(Qt.AlignCenter)
        control_layout.addWidget(title_label)
        
        # 主要按钮区域
        button_frame = QFrame()
        button_layout = QHBoxLayout(button_frame)
        button_layout.setSpacing(8)  # 进一步减小按钮间距
        button_layout.setContentsMargins(3, 5, 3, 5)  # 进一步减小边距
        
        # 统一按钮尺寸 - 超紧凑型
        button_size = (55, 25)  # 进一步减小按钮尺寸
        
        # 录制按钮
        self.record_btn = QPushButton("录制")
        self.record_btn.setFixedSize(*button_size)
        self.record_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
        """)
        button_layout.addWidget(self.record_btn)
        
        # 重放按钮
        self.replay_btn = QPushButton("重放")
        self.replay_btn.setFixedSize(*button_size)
        self.replay_btn.setEnabled(False)
        self.replay_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5dade2;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
                color: #7f8c8d;
            }
        """)
        button_layout.addWidget(self.replay_btn)
        
        # 清除按钮
        clear_btn = QPushButton("清除")
        clear_btn.setFixedSize(*button_size)
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #a6acaf;
            }
        """)
        clear_btn.clicked.connect(self.clear_data)
        button_layout.addWidget(clear_btn)
        
        # 测试按钮
        test_btn = QPushButton("测试")
        test_btn.setFixedSize(*button_size)
        test_btn.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #f5b041;
            }
        """)
        test_btn.clicked.connect(self.create_test_data)
        button_layout.addWidget(test_btn)
        
        control_layout.addWidget(button_frame)
        
        # 重放配置区域 - 使用专业的 GroupBox 样式
        config_group = QGroupBox("重放配置")
        config_group.setStyleSheet("""
            QGroupBox {
                font-size: 9px;
                font-weight: bold;
                color: #2c3e50;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                margin-top: 8px;
                padding-top: 5px;
                background-color: #f8f9fa;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 8px;
                background-color: #f8f9fa;
                border: none;
            }
        """)
        config_layout = QGridLayout(config_group)
        config_layout.setSpacing(4)  # 优化间距
        config_layout.setContentsMargins(8, 8, 8, 8)  # 优化边距
        
        # 定义简化的输入控件样式，使用系统默认箭头
        spinbox_style = """
            QSpinBox, QDoubleSpinBox {
                border: 1px solid #cbd5e0;
                border-radius: 4px;
                padding: 3px 6px;
                font-size: 8px;
                font-weight: 500;
                background: white;
                selection-background-color: #4299e1;
                selection-color: white;
                min-height: 16px;
                max-height: 16px;
                color: #2d3748;
            }
            QSpinBox:focus, QDoubleSpinBox:focus {
                border: 2px solid #4299e1;
                outline: none;
            }
            QSpinBox:hover, QDoubleSpinBox:hover {
                border: 1px solid #4299e1;
            }
            QSpinBox:disabled, QDoubleSpinBox:disabled {
                background: #f5f5f5;
                color: #999;
                border: 1px solid #ddd;
            }
        """
        
        # 循环次数
        loop_label = QLabel("循环次数:")
        loop_label.setStyleSheet("font-size: 8px; color: #2c3e50; font-weight: 500;")
        config_layout.addWidget(loop_label, 0, 0)
        self.loop_spin = QSpinBox()
        self.loop_spin.setRange(1, 1000)
        self.loop_spin.setValue(1)
        self.loop_spin.setStyleSheet(spinbox_style)
        config_layout.addWidget(self.loop_spin, 0, 1)
        
        # 无限循环
        self.infinite_check = QCheckBox("无限循环")
        self.infinite_check.setStyleSheet("""
            QCheckBox {
                font-size: 8px;
                color: #2d3748;
                font-weight: 500;
                spacing: 6px;
            }
            QCheckBox::indicator {
                width: 14px;
                height: 14px;
                border: 1px solid #cbd5e0;
                border-radius: 3px;
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                           stop: 0 #ffffff, stop: 1 #f7fafc);
            }
            QCheckBox::indicator:hover {
                border: 1px solid #a0aec0;
                background: white;
            }
            QCheckBox::indicator:checked {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                           stop: 0 #4299e1, stop: 1 #3182ce);
                border: 1px solid #3182ce;
                image: url(data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTAiIGhlaWdodD0iMTAiIHZpZXdCb3g9IjAgMCAxMCAxMCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPHBhdGggZD0iTTggM0w0IDdMMiA1IiBzdHJva2U9IndoaXRlIiBzdHJva2Utd2lkdGg9IjEuNSIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIi8+Cjwvc3ZnPgo=);
            }
            QCheckBox::indicator:checked:hover {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                           stop: 0 #5a9fd8, stop: 1 #4299e1);
            }
            QCheckBox::indicator:disabled {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                           stop: 0 #f7fafc, stop: 1 #edf2f7);
                border: 1px solid #e2e8f0;
            }
        """)
        self.infinite_check.toggled.connect(self.on_infinite_toggle)
        config_layout.addWidget(self.infinite_check, 0, 2)
        
        # 播放速度
        speed_label = QLabel("播放速度:")
        speed_label.setStyleSheet("font-size: 8px; color: #2c3e50; font-weight: 500;")
        config_layout.addWidget(speed_label, 1, 0)
        self.speed_spin = QDoubleSpinBox()
        self.speed_spin.setRange(0.1, 10.0)
        self.speed_spin.setValue(1.0)
        self.speed_spin.setSingleStep(0.1)
        self.speed_spin.setSuffix("x")
        self.speed_spin.setStyleSheet(spinbox_style)
        config_layout.addWidget(self.speed_spin, 1, 1)
        
        # 开始延迟
        delay_label = QLabel("开始延迟:")
        delay_label.setStyleSheet("font-size: 8px; color: #2c3e50; font-weight: 500;")
        config_layout.addWidget(delay_label, 1, 2)
        self.delay_spin = QDoubleSpinBox()
        self.delay_spin.setRange(0.0, 10.0)
        self.delay_spin.setValue(1.0)
        self.delay_spin.setSingleStep(0.5)
        self.delay_spin.setSuffix("秒")
        self.delay_spin.setStyleSheet(spinbox_style)
        config_layout.addWidget(self.delay_spin, 1, 3)
        
        control_layout.addWidget(config_group)
        
        # 状态显示区域
        status_frame = QFrame()
        status_layout = QHBoxLayout(status_frame)
        
        # 录制状态
        self.record_status_label = QLabel("● 未录制")
        self.record_status_label.setStyleSheet("color: #e74c3c; font-weight: bold;")
        status_layout.addWidget(self.record_status_label)
        
        status_layout.addStretch()
        
        # 重放状态
        self.replay_status_label = QLabel("● 未重放")
        self.replay_status_label.setStyleSheet("color: #95a5a6; font-weight: bold;")
        status_layout.addWidget(self.replay_status_label)
        
        control_layout.addWidget(status_frame)
        
        # 进度显示
        progress_frame = QFrame()
        progress_layout = QVBoxLayout(progress_frame)
        
        # 循环进度
        self.loop_label = QLabel("")
        self.loop_label.setStyleSheet("color: #e67e22; font-weight: bold;")
        progress_layout.addWidget(self.loop_label)
        
        # 重放进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        progress_layout.addWidget(self.progress_bar)
        
        control_layout.addWidget(progress_frame)
        
        # 统计信息
        self.stats_label = QLabel("数据点: 0 | 时长: 0.0秒 | 距离: 0像素 | 点击: 0次 | 滚轮: 0次")
        self.stats_label.setStyleSheet("color: #34495e; font-size: 12px;")
        control_layout.addWidget(self.stats_label)
        
        # 文件操作按钮
        file_frame = QFrame()
        file_layout = QHBoxLayout(file_frame)
        file_layout.setSpacing(8)  # 进一步减小按钮间距
        file_layout.setContentsMargins(3, 3, 3, 3)  # 进一步减小边距
        
        save_btn = QPushButton("保存数据")
        save_btn.setMinimumHeight(22)  # 进一步减小按钮高度
        save_btn.clicked.connect(self.save_data)
        file_layout.addWidget(save_btn)
        
        load_btn = QPushButton("加载数据")
        load_btn.setMinimumHeight(22)  # 进一步减小按钮高度
        load_btn.clicked.connect(self.load_data)
        file_layout.addWidget(load_btn)
        
        control_layout.addWidget(file_frame)
        
        # 添加左侧面板到分割器
        main_splitter.addWidget(scroll_area)
        
        # 右侧面板 - 轨迹预览和裁剪（上下结构）
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # 轨迹预览组件
        preview_group = QGroupBox("轨迹预览")
        preview_group_layout = QVBoxLayout(preview_group)
        
        self.trajectory_preview = TrajectoryPreviewWidget()
        preview_group_layout.addWidget(self.trajectory_preview)
        
        right_layout.addWidget(preview_group)
        
        # 时间线裁剪组件
        timeline_group = QGroupBox("轨迹裁剪")
        timeline_layout = QVBoxLayout(timeline_group)
        
        self.timeline_widget = TimelineWidget()
        self.timeline_widget.time_range_changed.connect(self.on_time_range_changed)
        timeline_layout.addWidget(self.timeline_widget)
        
        right_layout.addWidget(timeline_group)
        
        # 添加右侧面板到分割器
        main_splitter.addWidget(right_panel)
        
        # 设置分割器比例（左侧:280px, 右侧:155px，减少50%）
        main_splitter.setSizes([280, 155])
    
    def setup_connections(self):
        """设置信号连接"""
        self.record_btn.clicked.connect(self.toggle_recording)
        self.replay_btn.clicked.connect(self.toggle_replay)
    
    def on_infinite_toggle(self, checked):
        """处理无限循环切换"""
        self.loop_spin.setEnabled(not checked)
    
    def toggle_recording(self):
        """切换录制状态"""
        if self.is_replaying:
            QMessageBox.warning(self, "警告", "重放进行中，无法录制")
            return
        
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()
    
    def start_recording(self):
        """开始录制"""
        try:
            # 检查滚轮权限并显示相应提示
            scroll_available = self.check_scroll_permissions()
            
            self.is_recording = True
            self.mouse_data = []
            
            # 更新界面，显示滚轮状态
            self.record_btn.setText("停止录制")
            self.record_btn.setStyleSheet(
                "QPushButton { background-color: #e74c3c; color: white; font-weight: bold; }"
                "QPushButton:hover { background-color: #ec7063; }"
            )
            
            if scroll_available:
                self.record_status_label.setText("● 录制中... (滚轮: ✅)")
                self.record_status_label.setToolTip("滚轮功能正常工作")
            else:
                self.record_status_label.setText("● 录制中... (滚轮: ⚠️ 需要权限)")
                self.record_status_label.setToolTip(
                    "滚轮功能需要权限：\n"
                    "系统偏好设置 → 安全性与隐私 → 隐私 → 辅助功能\n"
                    "添加 Terminal 到允许列表"
                )
                
            self.record_status_label.setStyleSheet("color: #27ae60; font-weight: bold;")
            
            # 禁用重放按钮
            self.replay_btn.setEnabled(False)
            
            # 启动录制线程
            self.recorder_thread = MouseRecorderThread()
            self.recorder_thread.data_updated.connect(self.on_data_updated)
            self.recorder_thread.start_recording()
            
            # 如果滚轮不可用，显示提示消息
            if not scroll_available:
                QMessageBox.information(self, "滚轮功能提示",
                    "滚轮功能需要macOS权限才能正常工作。\n\n"
                    "请按以下步骤设置：\n"
                    "1. 打开 系统偏好设置\n"
                    "2. 安全性与隐私 → 隐私 → 辅助功能\n"
                    "3. 添加 Terminal 到允许列表\n"
                    "4. 重启程序\n\n"
                    "当前仍可录制鼠标移动和点击事件。")
            
            print(f"开始录制鼠标轨迹... 滚轮功能: {'启用' if scroll_available else '需要权限'}")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"启动录制失败: {str(e)}")
            self.is_recording = False
    
    def check_scroll_permissions(self):
        """检查滚轮权限并返回状态"""
        try:
            if not PYNPUT_AVAILABLE:
                return False
                
            # 创建一个测试监听器
            test_events = []
            
            def test_scroll(x, y, dx, dy):
                test_events.append((x, y, dx, dy))
                return False  # 立即停止
                
            # 尝试创建监听器
            test_listener = mouse.Listener(on_scroll=test_scroll)
            test_listener.start()
            
            # 短暂等待确保监听器启动
            time.sleep(0.1)
            test_listener.stop()
            
            # 如果能成功创建和停止监听器，说明权限正常
            return True
            
        except Exception as e:
            print(f"⚠️ 滚轮权限检查失败: {e}")
            return False
    
    def test_scroll_function(self):
        """测试滚轮功能"""
        try:
            if not PYNPUT_AVAILABLE:
                QMessageBox.warning(self, "测试失败", "pynput库未安装")
                return
                
            # 显示测试对话框
            reply = QMessageBox.question(self, "滚轮功能测试",
                "即将执行滚轮测试：\n\n"
                "1. 请打开一个可滚动的窗口（如网页、文本编辑器）\n"
                "2. 将鼠标放在可滚动区域\n"
                "3. 点击'是'开始5秒倒计时测试\n\n"
                "测试将执行多种滚轮操作。",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.Yes)
                
            if reply != QMessageBox.Yes:
                return
                
            # 开始倒计时
            for i in range(5, 0, -1):
                QMessageBox.information(self, "倒计时", 
                    f"滚轮测试将在 {i} 秒后开始...\n\n"
                    "请确保鼠标在可滚动区域")
                    
            # 执行滚轮测试
            mouse_controller = mouse.Controller()
            current_pos = mouse_controller.position
            
            print(f"🧪 开始滚轮测试，当前位置: {current_pos}")
            
            # 测试序列
            test_sequence = [
                ("1. 小幅度向上滚动", 0, 3),
                ("2. 小幅度向下滚动", 0, -3),
                ("3. 中等幅度向上滚动", 0, 6),
                ("4. 中等幅度向下滚动", 0, -6),
                ("5. 大幅度向上滚动", 0, 10),
                ("6. 大幅度向下滚动", 0, -10),
                ("7. 水平向右滚动", 5, 0),
                ("8. 水平向左滚动", -5, 0),
            ]
            
            success_count = 0
            for description, dx, dy in test_sequence:
                try:
                    print(f"🔄 {description}: dx={dx}, dy={dy}")
                    mouse_controller.scroll(dx, dy)
                    time.sleep(0.8)  # 每次测试间隔
                    success_count += 1
                except Exception as e:
                    print(f"❌ {description} 失败: {e}")
                    
            # 显示测试结果
            QMessageBox.information(self, "测试结果",
                f"滚轮测试完成！\n\n"
                f"成功执行: {success_count}/{len(test_sequence)} 个测试\n\n"
                f"如果您没有看到滚动效果，可能的原因：\n"
                f"1. macOS权限问题（辅助功能/输入监控）\n"
                f"2. 目标应用程序不响应程序化滚轮\n"
                f"3. 鼠标不在正确的可滚动区域")
                
        except Exception as e:
            QMessageBox.warning(self, "测试失败", f"滚轮测试出错: {e}")
    
    def stop_recording(self):
        """停止录制"""
        try:
            self.is_recording = False
            
            # 停止线程
            if self.recorder_thread:
                self.recorder_thread.stop_recording()
                self.mouse_data = self.recorder_thread.mouse_data.copy()
                self.recorder_thread = None
            
            # 更新界面
            self.record_btn.setText("录制")
            self.record_btn.setStyleSheet(
                "QPushButton { background-color: #27ae60; color: white; font-weight: bold; }"
                "QPushButton:hover { background-color: #2ecc71; }"
            )
            self.record_status_label.setText("● 已停止")
            self.record_status_label.setStyleSheet("color: #e74c3c; font-weight: bold;")
            
            # 启用重放按钮
            if self.mouse_data:
                self.replay_btn.setEnabled(True)
            
            # 更新预览和时间线
            self.update_preview_and_timeline()
            
            print(f"录制完成，共记录 {len(self.mouse_data)} 个数据点")
            
        except Exception as e:
            print(f"停止录制时出错: {str(e)}")
    
    def toggle_replay(self):
        """切换重放状态"""
        if not self.mouse_data:
            QMessageBox.warning(self, "警告", "没有数据可以重放")
            return
        
        if self.is_recording:
            QMessageBox.warning(self, "警告", "录制进行中，无法重放")
            return
        
        if not self.is_replaying:
            self.start_replay()
        else:
            self.stop_replay()
    
    def start_replay(self):
        """开始重放"""
        try:
            # 检查鼠标控制权限
            if not self.check_mouse_control_permission():
                QMessageBox.critical(self, "权限错误",
                    "无法控制鼠标！\n\n在macOS上，请按以下步骤授予权限：\n"
                    "1. 打开 系统偏好设置 → 安全性与隐私 → 隐私\n"
                    "2. 选择 '辅助功能'\n"
                    "3. 点击锁图标解锁\n"
                    "4. 添加 Terminal 或 Python 到允许列表\n"
                    "5. 重新启动程序")
                return
            
            self.is_replaying = True
            
            # 获取配置
            speed = self.speed_spin.value()
            loops = 0 if self.infinite_check.isChecked() else self.loop_spin.value()
            infinite = self.infinite_check.isChecked()
            delay = self.delay_spin.value()
            
            # 获取时间范围
            start_time, end_time = self.timeline_widget.get_time_range()
            
            # 检查是否有有效的时间范围
            total_duration = self.mouse_data[-1]['timestamp'] if self.mouse_data else 0.0
            if start_time >= end_time or end_time > total_duration:
                QMessageBox.warning(self, "时间范围错误", "请选择有效的时间范围")
                return
            
            print(f"重放配置: 速度{speed}x, 循环{loops}次, 时间范围{start_time:.1f}s-{end_time:.1f}s")
            
            # 更新界面
            self.replay_btn.setText("停止重放")
            self.replay_btn.setStyleSheet(
                "QPushButton { background-color: #e74c3c; color: white; font-weight: bold; }"
                "QPushButton:hover { background-color: #ec7063; }"
            )
            self.replay_status_label.setText("● 重放中...")
            self.replay_status_label.setStyleSheet("color: #3498db; font-weight: bold;")
            
            # 禁用录制按钮
            self.record_btn.setEnabled(False)
            
            # 显示进度条
            self.progress_bar.setVisible(True)
            self.progress_bar.setMaximum(len(self.mouse_data))
            self.progress_bar.setValue(0)
            
            # 启动重放线程
            self.replay_thread = MouseReplayThread(self.mouse_data)
            self.replay_thread.progress_updated.connect(self.on_progress_updated)
            self.replay_thread.loop_updated.connect(self.on_loop_updated)
            self.replay_thread.replay_finished.connect(self.on_replay_finished)
            self.replay_thread.user_intervention_detected.connect(self.on_user_intervention)
            self.replay_thread.start_replay(speed, loops, infinite, delay, start_time, end_time)
            
            print(f"开始重放，共 {len(self.mouse_data)} 个数据点，速度 {speed}x")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"启动重放失败: {str(e)}")
            self.is_replaying = False
    
    def stop_replay(self):
        """停止重放"""
        try:
            self.is_replaying = False
            
            # 停止线程
            if self.replay_thread:
                self.replay_thread.stop_replay()
                self.replay_thread = None
            
            # 更新界面
            self.replay_btn.setText("重放")
            self.replay_btn.setStyleSheet(
                "QPushButton { background-color: #3498db; color: white; font-weight: bold; }"
                "QPushButton:hover { background-color: #5dade2; }"
            )
            self.replay_status_label.setText("● 已停止")
            self.replay_status_label.setStyleSheet("color: #95a5a6; font-weight: bold;")
            
            # 启用录制按钮
            self.record_btn.setEnabled(True)
            
            # 隐藏进度条
            self.progress_bar.setVisible(False)
            self.loop_label.setText("")
            
            print("重放已停止")
            
        except Exception as e:
            print(f"停止重放时出错: {str(e)}")
    
    def check_mouse_control_permission(self):
        """检查鼠标控制权限"""
        try:
            if not PYNPUT_AVAILABLE:
                return False
            
            mouse_controller = mouse.Controller()
            original_pos = mouse_controller.position
            
            # 尝试轻微移动鼠标
            test_pos = (original_pos[0] + 1, original_pos[1])
            mouse_controller.position = test_pos
            time.sleep(0.01)
            
            current_pos = mouse_controller.position
            success = abs(current_pos[0] - test_pos[0]) < 2
            
            # 恢复原始位置
            mouse_controller.position = original_pos
            
            return success
            
        except Exception as e:
            print(f"权限检查出错: {e}")
            return False
    
    def on_data_updated(self, data_point):
        """处理新的数据点"""
        # 可以在这里添加实时显示逻辑
        pass
    
    def on_progress_updated(self, current, total):
        """更新重放进度"""
        self.progress_bar.setValue(current)
    
    def on_loop_updated(self, current_loop, total_loops):
        """更新循环显示"""
        if total_loops == 0:  # 无限循环
            self.loop_label.setText(f"🔄 第 {current_loop} 次 (无限循环)")
        else:
            progress = (current_loop / total_loops) * 100
            self.loop_label.setText(f"🔢 第 {current_loop}/{total_loops} 次 ({progress:.0f}%)")
    
    def on_replay_finished(self):
        """重放完成"""
        QMessageBox.information(self, "重放完成", "重放已完成！")
        self.stop_replay()
    
    def on_user_intervention(self, message):
        """处理用户干预事件"""
        # 自动停止重放
        self.stop_replay()
        # 显示警告消息
        QMessageBox.warning(self, "用户干预检测", message)
    
    def on_time_range_changed(self, start_time, end_time):
        """处理时间范围变化"""
        if self.mouse_data:
            # 更新轨迹预览
            self.trajectory_preview.update_trajectory(self.mouse_data, start_time, end_time)
            print(f"预览更新：{start_time:.1f}s - {end_time:.1f}s")
    
    def update_preview_and_timeline(self):
        """更新预览和时间线"""
        if not self.mouse_data:
            return
        
        # 计算总时长
        total_duration = self.mouse_data[-1]['timestamp'] if self.mouse_data else 0.0
        
        # 更新时间线组件
        self.timeline_widget.set_duration(total_duration)
        
        # 更新轨迹预览（全部范围）
        self.trajectory_preview.update_trajectory(self.mouse_data, 0.0, total_duration)
    
    def update_stats(self):
        """更新统计信息"""
        try:
            if not self.mouse_data:
                self.stats_label.setText("数据点: 0 | 时长: 0.0秒 | 距离: 0像素 | 点击: 0次 | 滚轮: 0次")
                return
            
            data_points = len(self.mouse_data)
            duration = self.mouse_data[-1]['timestamp'] if self.mouse_data else 0
            
            # 计算总移动距离
            total_distance = 0
            move_points = [d for d in self.mouse_data if d['event'] == 'move']
            
            if len(move_points) > 1:
                for i in range(1, len(move_points)):
                    dx = move_points[i]['x'] - move_points[i-1]['x']
                    dy = move_points[i]['y'] - move_points[i-1]['y']
                    total_distance += (dx*dx + dy*dy)**0.5
            
            # 统计点击次数
            click_count = len([d for d in self.mouse_data if 'click' in d['event'] and 'pressed' in d['event']])
            
            # 统计滚轮次数
            scroll_count = len([d for d in self.mouse_data if 'scroll' in d['event']])
            
            # 更新界面显示
            self.stats_label.setText(
                f"数据点: {data_points} | 时长: {duration:.1f}秒 | "
                f"距离: {total_distance:.0f}像素 | 点击: {click_count}次 | 滚轮: {scroll_count}次"
            )
            
        except Exception as e:
            print(f"更新统计信息时出错: {str(e)}")
    
    def clear_data(self):
        """清除数据"""
        if self.is_recording:
            QMessageBox.warning(self, "警告", "请先停止录制再清除数据")
            return
        
        if self.is_replaying:
            QMessageBox.warning(self, "警告", "请先停止重放再清除数据")
            return
        
        if self.mouse_data:
            reply = QMessageBox.question(self, "确认", "确定要清除所有数据吗？",
                                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, 
                                        QMessageBox.StandardButton.No)
            if reply != QMessageBox.StandardButton.Yes:
                return
        
        self.mouse_data = []
        self.replay_btn.setEnabled(False)
        
        # 清空预览和时间线
        self.timeline_widget.set_duration(0.0)
        self.trajectory_preview.update_trajectory([], 0.0, 0.0)
        
        print("数据已清除")
    
    def create_test_data(self):
        """创建测试数据"""
        if self.is_recording or self.is_replaying:
            return
        
        # 生成一个小的矩形轨迹
        test_data = []
        start_x, start_y = 500, 300
        width, height = 200, 100
        
        # 生成矩形路径
        points = [
            (start_x, start_y),
            (start_x + width, start_y),
            (start_x + width, start_y + height),
            (start_x, start_y + height),
            (start_x, start_y)
        ]
        
        timestamp = 0.0
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]
            
            # 在两点间插值
            steps = 20
            for step in range(steps + 1):
                t = step / steps
                x = int(x1 + (x2 - x1) * t)
                y = int(y1 + (y2 - y1) * t)
                
                test_data.append({
                    'timestamp': timestamp,
                    'x': x,
                    'y': y,
                    'event': 'move'
                })
                
                timestamp += 0.05
        
        # 添加一个点击事件
        test_data.append({
            'timestamp': timestamp,
            'x': start_x + width // 2,
            'y': start_y + height // 2,
            'event': 'click_left_pressed'
        })
        
        test_data.append({
            'timestamp': timestamp + 0.1,
            'x': start_x + width // 2,
            'y': start_y + height // 2,
            'event': 'click_left_released'
        })
        
        self.mouse_data = test_data
        self.replay_btn.setEnabled(True)
        
        # 更新预览和时间线
        self.update_preview_and_timeline()
        
        QMessageBox.information(self, "测试数据",
            f"已创建测试数据：\n\n• {len(test_data)} 个数据点\n"
            f"• 矩形轨迹 ({width}x{height} 像素)\n• 1 次点击\n\n"
            "现在可以点击 '重放' 测试功能！")
        
    
    def save_data(self):
        """保存数据"""
        if not self.mouse_data:
            QMessageBox.warning(self, "警告", "没有数据可保存")
            return
        
        file_path, file_filter = QFileDialog.getSaveFileName(
            self,
            "保存鼠标轨迹数据",
            "",
            "JSON files (*.json);;CSV files (*.csv)"
        )
        
        if not file_path:
            return
        
        try:
            if file_path.endswith('.csv'):
                with open(file_path, 'w', newline='', encoding='utf-8') as f:
                    import csv
                    writer = csv.DictWriter(f, fieldnames=['timestamp', 'x', 'y', 'event'])
                    writer.writeheader()
                    writer.writerows(self.mouse_data)
            else:
                # 计算统计信息
                move_points = [d for d in self.mouse_data if d['event'] == 'move']
                click_count = len([d for d in self.mouse_data if 'click' in d['event'] and 'pressed' in d['event']])
                
                total_distance = 0
                if len(move_points) > 1:
                    for i in range(1, len(move_points)):
                        dx = move_points[i]['x'] - move_points[i-1]['x']
                        dy = move_points[i]['y'] - move_points[i-1]['y']
                        total_distance += (dx*dx + dy*dy)**0.5
                
                data_to_save = {
                    'metadata': {
                        'created_at': datetime.now().isoformat(),
                        'total_points': len(self.mouse_data),
                        'move_points': len(move_points),
                        'click_count': click_count,
                        'duration': self.mouse_data[-1]['timestamp'] if self.mouse_data else 0,
                        'total_distance': round(total_distance, 2),
                        'version': '2.0',
                        'created_with': 'Qt Mouse Tracker'
                    },
                    'data': self.mouse_data
                }
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data_to_save, f, indent=2, ensure_ascii=False)
            
            QMessageBox.information(self, "成功", f"数据已保存到:\n{file_path}")
            print(f"数据已保存: {file_path}")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存失败:\n{str(e)}")
    
    def load_data(self):
        """加载数据"""
        if self.is_recording:
            QMessageBox.warning(self, "警告", "请先停止录制再加载数据")
            return
        
        if self.is_replaying:
            QMessageBox.warning(self, "警告", "请先停止重放再加载数据")
            return
        
        file_path, file_filter = QFileDialog.getOpenFileName(
            self,
            "加载鼠标轨迹数据",
            "",
            "JSON files (*.json);;CSV files (*.csv)"
        )
        
        if not file_path:
            return
        
        try:
            if file_path.endswith('.csv'):
                self.mouse_data = []
                with open(file_path, 'r', encoding='utf-8') as f:
                    import csv
                    reader = csv.DictReader(f)
                    for row in reader:
                        self.mouse_data.append({
                            'timestamp': float(row['timestamp']),
                            'x': int(float(row['x'])),
                            'y': int(float(row['y'])),
                            'event': row['event']
                        })
            else:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, dict) and 'data' in data:
                        self.mouse_data = data['data']
                        # 显示元数据信息
                        if 'metadata' in data:
                            meta = data['metadata']
                            info_text = f"文件信息:\n"
                            info_text += f"创建时间: {meta.get('created_at', '未知')}\n"
                            info_text += f"数据点: {meta.get('total_points', len(self.mouse_data))}\n"
                            info_text += f"录制时长: {meta.get('duration', 0):.1f}秒\n"
                            if 'total_distance' in meta:
                                info_text += f"总距离: {meta['total_distance']}像素\n"
                            if 'click_count' in meta:
                                info_text += f"点击次数: {meta['click_count']}\n"
                            print(info_text)
                    else:
                        self.mouse_data = data
            
            # 启用重放按钮
            if self.mouse_data:
                self.replay_btn.setEnabled(True)
            
            # 更新预览和时间线
            self.update_preview_and_timeline()
            
            QMessageBox.information(self, "成功",
                f"数据已加载:\n{file_path}\n共 {len(self.mouse_data)} 个数据点")
            print(f"数据已加载: {file_path}, {len(self.mouse_data)} 个数据点")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载失败:\n{str(e)}")
    
    def closeEvent(self, event):
        """程序关闭时的清理工作"""
        if self.is_recording:
            self.stop_recording()
        if self.is_replaying:
            self.stop_replay()
        event.accept()


if __name__ == "__main__":
    try:
        # 检查Python版本
        if sys.version_info < (3, 6):
            print("错误: 需要Python 3.6或更高版本")
            sys.exit(1)
        
        app = QApplication(sys.argv)
        app.setApplicationName("鼠标轨迹录制器")
        app.setApplicationVersion("2.0 (Qt版本)")
        
        # 设置应用程序样式
        app.setStyleSheet("""
            QWidget {
                font-family: "Helvetica Neue", "Arial", sans-serif;
                font-size: 13px;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 8px;
                margin: 8px 0px;
                padding-top: 15px;
                background-color: #fafafa;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 8px 0 8px;
                background-color: white;
                border-radius: 3px;
            }
            QPushButton {
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                padding: 6px 12px;   /* 减小内边距 */
                min-height: 22px;     /* 减小最小高度 */
                font-weight: 500;
                margin: 1px;          /* 减小外边距 */
            }
            QPushButton:hover {
                border: 2px solid #3498db;
                background-color: #f8f9fa;
            }
            QPushButton:pressed {
                background-color: #ecf0f1;
            }
            QPushButton:disabled {
                color: #7f8c8d;
                background-color: #ecf0f1;
            }
            QSpinBox, QDoubleSpinBox {
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                padding: 4px 8px;
                min-height: 20px;
            }
            QCheckBox {
                spacing: 8px;
                font-weight: 500;
            }
            QProgressBar {
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                text-align: center;
                background-color: #ecf0f1;
            }
            QProgressBar::chunk {
                background-color: #3498db;
                border-radius: 3px;
            }
        """)
        
        window = Widget()
        window.show()
        
        print("=" * 50)
        print("鼠标轨迹录制器 - Qt版本 已启动")
        print("=" * 50)
        print("功能说明:")
        print("📹 录制功能:")
        print("  1. 点击'录制'按钮开始记录鼠标轨迹")
        print("  2. 移动鼠标、点击操作和滚轮操作都会被记录")
        print("  3. 点击'停止录制'结束记录")
        print()
        print("🎬 重放功能:")
        print("  1. 录制完成后可以点击'重放'")
        print("  2. 可以调整重放速度和循环次数")
        print("  3. 支持无限循环和延迟开始")
        print()
        print("💾 文件操作:")
        print("  1. 可以保存轨迹数据为JSON或CSV格式")
        print("  2. 可以加载之前保存的轨迹数据进行重放")
        print()
        print("⚠️  注意事项:")
        print("  1. 重放会实际控制鼠标，请确保安全")
        print("  2. macOS可能需要授予辅助功能权限")
        print("  3. 重放过程中不要手动移动鼠标")
        print("=" * 50)
        
        sys.exit(app.exec())
        
    except KeyboardInterrupt:
        print("\n程序被用户中断")
    except Exception as e:
        print(f"程序运行出错: {e}")
        import traceback
        traceback.print_exc()
