#!/bin/bash
# arma la version: actualiza las horas de desarrollo que muestra el menu y despues construye
cd "$(dirname "$0")/.."; R=$(ls -S $HOME/.claude/projects/*/*.jsonl 2>/dev/null | head -1); [ -n "$R" ] && python3 -W ignore tools/horas.py "$R"; node build.mjs | tail -1 | cut -c1-60
