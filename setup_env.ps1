# 自动化创建 Python 3.10 虚拟环境并安装依赖（PowerShell 版）
# 请确保已安装 Python 3.10，并 python3.10 命令可用

$envPath = "venv"
python3.10 -m venv $envPath
.\$envPath\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install pandas requests p5
Write-Host "Environment setup complete. You can now run: python main.py"
Pause
