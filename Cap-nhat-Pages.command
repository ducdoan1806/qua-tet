#!/bin/zsh
cd "$(dirname "$0")" || exit 1
exec python3 -B pages_script.py
