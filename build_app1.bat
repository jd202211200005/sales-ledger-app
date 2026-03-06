@echo off
REM 打包 run_app1.py 为独立 EXE（需先安装 pyinstaller）

REM 1. 激活你的虚拟环境（如有），例如：
REM call .venv\Scripts\activate

REM 2. 调用 PyInstaller 打包（使用纯英文名称，避免路径编码问题）
set APP_NAME=sales_ledger_app

pyinstaller ^
  --noconfirm ^
  --onefile ^
  --collect-all streamlit ^
  --name "%APP_NAME%" ^
  --add-data "app1.py;." ^
  --add-data "logo.jpg;." ^
  run_app1.py

echo.
echo 若打包成功，可在 dist\ 目录下找到 "%APP_NAME%.exe"。
pause

