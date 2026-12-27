@echo off
chcp 65001 >nul
setlocal
set "ROOT=%~dp0"
cd /d "%ROOT%код"
set "PS=powershell -NoProfile -ExecutionPolicy Bypass -File"
set "N=%~1"
if not "%N%"=="" goto run
:menu
echo.
echo  1  Чотири версії образу: час і розмір
echo  2  Ізоляція, обмеження, коди виходу, томи, секрет у шарі
echo  3  Крамниця в Docker Compose: http://localhost:8080/catalog
echo  4  Зупинити Compose і стерти його дані
echo  5  Кластер Kubernetes із трьох вузлів і крамниця в ньому
echo  6  Оновлення під навантаженням: з пробами й без
echo  7  Самовідновлення та типові збої
echo  8  Автомасштабування
echo  9  Видалити кластер
echo  0  Вихід
set "N="
set /p N="Номер: "
:run
if "%N%"=="1" %PS% "%ROOT%образи.ps1"
if "%N%"=="2" %PS% "%ROOT%ізоляція.ps1"
if "%N%"=="3" docker compose --profile tools up -d --build --wait && docker compose ps
if "%N%"=="4" docker compose --profile tools down -v
if "%N%"=="5" %PS% "%ROOT%кластер.ps1"
if "%N%"=="6" %PS% "%ROOT%оновлення.ps1"
if "%N%"=="7" %PS% "%ROOT%збої.ps1"
if "%N%"=="8" %PS% "%ROOT%масштаб.ps1"
if "%N%"=="9" kind delete cluster -n kramnytsia
if "%N%"=="0" exit /b
if not "%~1"=="" exit /b
goto menu
