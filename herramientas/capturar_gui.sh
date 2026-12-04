#!/bin/bash
# Escritorio virtual 1366x768 con gestor de ventanas y barra de tareas
export DISPLAY=:99 SDL_AUDIODRIVER=dummy HOME=/home/gilberto LANG=es_MX.UTF-8 LC_ALL=es_MX.UTF-8
Xvfb :99 -screen 0 1366x768x24 >/dev/null 2>&1 & XV=$!
sleep 1.5
openbox >/dev/null 2>&1 & sleep 1
xsetroot -solid "#2f5d8a"
tint2 >/dev/null 2>&1 & sleep 1
/usr/bin/python3.12 herramientas/capturar_gui.py
kill %3 %2 $XV 2>/dev/null
