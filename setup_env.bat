@echo off
REM 自动化创建 Python 3.10 虚拟环境并安装依赖
REM 请确保已安装 Python 3.10，并 python3.10 命令可用

python3.10 -m venv venv
call venv\Scripts\activate
pip install --upgrade pip
pip install pandas requests p5

echo 环境已配置完毕，可运行 python main.py 查看效果。
pause
