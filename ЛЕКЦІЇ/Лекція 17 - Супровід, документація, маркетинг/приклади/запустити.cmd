@echo off
chcp 65001 >nul
setlocal
set "ROOT=%~dp0"
set "PS=powershell -NoProfile -ExecutionPolicy Bypass -File"
set "N=%~1"
if not "%N%"=="" goto run
:menu
echo.
echo  1  Інцидент за п'ять хвилин: панель, сповіщення, траса
echo  2  Опис API з коментарів і застаріла адреса
echo  3  Поступова заміна старої системи (Strangler Fig)
echo  4  Ліцензії пакетів, разом із непрямими
echo  5  Перевірка документації: посилання, власники, дати
echo  6  Гроші: клієнт, переписування, A/B-тест
echo  7  Індекс супроводжуваності до й після рефакторингу
echo  0  Вихід
set "N="
set /p N="Номер: "
:run
if "%N%"=="1" %PS% "%ROOT%інцидент.ps1"
if "%N%"=="2" %PS% "%ROOT%опис-api.ps1"
if "%N%"=="3" %PS% "%ROOT%заміна.ps1"
if "%N%"=="4" %PS% "%ROOT%ліцензії.ps1"
if "%N%"=="5" %PS% "%ROOT%документація.ps1"
if "%N%"=="6" %PS% "%ROOT%гроші.ps1"
if "%N%"=="7" %PS% "%ROOT%індекс.ps1"
if "%N%"=="0" exit /b
if not "%~1"=="" exit /b
goto menu
