@echo off
rem ESP32 声音配置器 启动器 - 双击本文件即可 (无需 Python 关联设置)
cd /d "%~dp0"
start "" "C:\Users\l1242\.platformio\penv\Scripts\pythonw.exe" gui.py
echo 配置器正在启动, 浏览器稍后会自动打开 127.0.0.1:8743 ...
echo 关闭配置器: 直接关闭浏览器标签即可 (约 3 分钟后服务自动退出)
timeout /t 5
