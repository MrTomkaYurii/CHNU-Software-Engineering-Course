@echo off
chcp 65001 >nul
setlocal
set "ROOT=%~dp0"
cd /d "%ROOT%код"
set "N=%~1"
if not "%N%"=="" goto run
:menu
echo.
echo  1  Дев'ять кроків проти еталона: 3840 сценаріїв на кожен
echo  2  Метрики після кожного кроку
echo  3  Метрики за класами
echo  4  Історія рефакторингу як git-репозиторій: крок дорівнює коміту
echo  5  Патерни та SOLID: 29 тестів
echo  6  Що кажуть аналізатори .NET про початковий код
echo  0  Вихід
set "N="
set /p N="Номер: "
:run
if "%N%"=="1" dotnet test tests\Steps.Tests --logger "console;verbosity=detailed"
if "%N%"=="2" dotnet run --project src\Metrics
if "%N%"=="3" dotnet run --project src\Metrics -- класи
if "%N%"=="4" powershell -NoProfile -ExecutionPolicy Bypass -File "%ROOT%історія.ps1"
if "%N%"=="5" dotnet test tests\Patterns.Tests --logger "console;verbosity=detailed"
if "%N%"=="6" powershell -NoProfile -ExecutionPolicy Bypass -File "%ROOT%аналізатори.ps1"
if "%N%"=="0" exit /b
if not "%~1"=="" exit /b
goto menu
