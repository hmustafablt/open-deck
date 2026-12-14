@echo off
title OpenDeck Server
cd /d "%~dp0"
call venv\Scripts\activate.bat
python server\main.py
pause
