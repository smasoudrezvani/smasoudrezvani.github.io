@echo off
rem Opens the redesigned site on this computer from the last local build in _site. Nothing is published.
python "%~dp0tools\serve.py" --open
if errorlevel 1 pause
