@echo off
chcp 65001 >nul
cd /d "%~dp0код"
dotnet run -c Release --project Shop.Host -- %*
pause
