@echo off
chcp 65001 >nul
set "GB="
for /f "delims=" %%G in ('where git 2^>nul') do if not defined GB if exist "%%~dpG..\bin\bash.exe" set "GB=%%~dpG..\bin\bash.exe"
if not defined GB if exist "%ProgramFiles%\Git\bin\bash.exe" set "GB=%ProgramFiles%\Git\bin\bash.exe"
if not defined GB echo Git for Windows not found: https://git-scm.com/download/win & pause & exit /b 1
cd /d "%~dp0сценарії"
"%GB%" menu.sh %*
pause
