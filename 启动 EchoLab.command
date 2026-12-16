#!/bin/zsh
cd "$(dirname "$0")" || exit 1
if ! command -v python3 >/dev/null; then
  echo "请先安装 Python 3.10 或以上版本。"
  read -r "answer?按回车键退出"
  exit 1
fi
python3 -B main.py
if [[ $? -ne 0 ]]; then read -r "answer?启动失败，请查看上方提示。按回车退出"; fi
