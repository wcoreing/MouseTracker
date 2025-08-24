@echo off
echo ================================================
echo     鼠标轨迹录制器 - Windows版本安装
echo ================================================
echo.

REM 创建程序目录
if not exist "C:\Program Files\MouseTracker" (
    mkdir "C:\Program Files\MouseTracker"
)

REM 复制程序文件
copy "鼠标轨迹录制器.exe" "C:\Program Files\MouseTracker\"
if %errorlevel% neq 0 (
    echo 错误: 无法复制程序文件，请以管理员身份运行此安装程序
    pause
    exit /b 1
)

REM 创建桌面快捷方式
echo 创建桌面快捷方式...
powershell -Command "& {$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\Desktop\鼠标轨迹录制器.lnk'); $Shortcut.TargetPath = 'C:\Program Files\MouseTracker\鼠标轨迹录制器.exe'; $Shortcut.Save()}"

REM 创建开始菜单快捷方式
if not exist "%APPDATA%\Microsoft\Windows\Start Menu\Programs\MouseTracker" (
    mkdir "%APPDATA%\Microsoft\Windows\Start Menu\Programs\MouseTracker"
)
powershell -Command "& {$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%APPDATA%\Microsoft\Windows\Start Menu\Programs\MouseTracker\鼠标轨迹录制器.lnk'); $Shortcut.TargetPath = 'C:\Program Files\MouseTracker\鼠标轨迹录制器.exe'; $Shortcut.Save()}"

echo.
echo ================================================
echo           安装完成！
echo ================================================
echo 程序已安装到: C:\Program Files\MouseTracker\
echo 桌面快捷方式已创建
echo 开始菜单快捷方式已创建
echo.
echo 现在可以通过桌面快捷方式启动程序
echo ================================================
pause
