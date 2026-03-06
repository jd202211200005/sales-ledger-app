#!/bin/bash
# 在 macOS 上打包 run_app1.py 为独立可执行文件（需先安装 pyinstaller）
# 注意：必须在 Mac 上运行此脚本，无法在 Windows 上交叉打包出 Mac 版

APP_NAME=sales_ledger_app

# macOS/Linux 下 --add-data 用冒号分隔，且路径需为绝对或相对当前目录
pyinstaller \
  --noconfirm \
  --onefile \
  --collect-all streamlit \
  --name "$APP_NAME" \
  --add-data "app1.py:." \
  --add-data "logo.jpg:." \
  run_app1.py

echo ""
echo "若打包成功，可在 dist/ 目录下找到 $APP_NAME（无 .exe 后缀，直接运行）。"
echo "运行方式：./dist/$APP_NAME"
