@echo off
rem Same build, reachable from a phone on the same Wi-Fi. Nothing is published.
python "%~dp0tools\serve.py" --lan
if errorlevel 1 pause
