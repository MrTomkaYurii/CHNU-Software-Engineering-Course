@echo off
chcp 65001 >nul
setlocal
set "ROOT=%~dp0"
cd /d "%ROOT%код"
set "N=%~1"
if not "%N%"=="" goto run
:menu
echo.
echo  1  Крамниця на http://127.0.0.1:5600 (лишити працювати для 7, 8, 9)
echo  2  Тести Selenium
echo  3  Ті самі тести, але браузер видно
echo  4  Досліди: стійкість локаторів і очікування, близько двох хвилин
echo  5  Досліди: хибна умова, винятки, доступність, підготовка через API
echo  6  Playwright і BDD
echo  7  Протокол WebDriver без Selenium (потрібен Grid на порту 4444)
echo  8  Колекція Postman через Newman (потрібен Node.js)
echo  9  Навантаження k6 (потрібен k6)
echo  0  Вихід
set "N="
set /p N="Номер: "
:run
if "%N%"=="1" dotnet run --project src\Shop -- --urls http://127.0.0.1:5600
if "%N%"=="2" dotnet test tests\Shop.UiTests --filter "FullyQualifiedName~UiTests.Tests" --logger "console;verbosity=normal"
if "%N%"=="3" call :headed
if "%N%"=="4" dotnet test tests\Shop.UiTests --filter "FullyQualifiedName~Lessons.Experiments" --logger "console;verbosity=detailed"
if "%N%"=="5" dotnet test tests\Shop.UiTests --filter "FullyQualifiedName~MoreExperiments" --logger "console;verbosity=detailed"
if "%N%"=="6" dotnet test tests\Shop.Playwright --logger "console;verbosity=normal"
if "%N%"=="6" dotnet test tests\Shop.Bdd --logger "console;verbosity=detailed"
if "%N%"=="7" powershell -NoProfile -ExecutionPolicy Bypass -File "%ROOT%протокол.ps1"
if "%N%"=="8" call npx --yes newman run "%ROOT%postman\shop.postman_collection.json"
if "%N%"=="9" k6 run "%ROOT%k6\orders.js"
if "%N%"=="0" exit /b
if not "%~1"=="" exit /b
goto menu

:headed
set "HEADED=1"
dotnet test tests\Shop.UiTests --filter "FullyQualifiedName~UiTests.Tests" --logger "console;verbosity=normal"
set "HEADED="
exit /b
