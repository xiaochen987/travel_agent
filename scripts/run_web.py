"""启动Web UI服务"""
import subprocess
import sys


def main():
    """启动Streamlit应用"""
    app_path = "src/travel_agent/web/app.py"
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", app_path])
    except KeyboardInterrupt:
        print("\n👋 Web服务已停止")


if __name__ == "__main__":
    main()
