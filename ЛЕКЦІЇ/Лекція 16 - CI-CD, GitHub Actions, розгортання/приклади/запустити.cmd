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
echo  1  Ті самі перевірки, що в конвеєрі, на своєму комп'ютері
echo  2  Кластер із двома версіями крамниці (потрібен для 3, 4, 7)
echo  3  Синьо-зелене розгортання
echo  4  Канаркове розгортання з автоматичним відкатом
echo  5  Зміна схеми бази без зупинки
echo  6  Інфраструктура як код: план, дрейф, виправлення (Terraform)
echo  7  GitOps: Argo CD повертає кластер до опису в Git
echo  8  Видалити кластер
echo  0  Вихід
set "N="
set /p N="Номер: "
:run
if "%N%"=="1" %PS% "%ROOT%перевірка.ps1"
if "%N%"=="2" %PS% "%ROOT%кластер.ps1"
if "%N%"=="3" %PS% "%ROOT%синьо-зелене.ps1"
if "%N%"=="4" %PS% "%ROOT%канарка.ps1"
if "%N%"=="5" %PS% "%ROOT%схема.ps1"
if "%N%"=="6" %PS% "%ROOT%інфраструктура.ps1"
if "%N%"=="7" %PS% "%ROOT%gitops.ps1"
if "%N%"=="8" kind delete cluster -n vypusk
if "%N%"=="0" exit /b
if not "%~1"=="" exit /b
goto menu
