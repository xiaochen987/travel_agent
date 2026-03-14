@echo off
REM Windows 启动脚本
echo 🌏 启动出行助手 Web UI...
echo.
streamlit run src/travel_agent/web/app.py
pause
