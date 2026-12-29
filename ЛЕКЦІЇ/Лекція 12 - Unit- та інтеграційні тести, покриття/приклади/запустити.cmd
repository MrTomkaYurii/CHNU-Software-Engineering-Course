@echo off
chcp 65001 >nul
setlocal
set "ROOT=%~dp0"
cd /d "%ROOT%код"
set "N=%~1"
if not "%N%"=="" goto run
:menu
echo.
echo  1  Модульні тести
echo  2  Інтеграційні тести (для PostgreSQL потрібен Docker, без нього два пропустяться)
echo  3  Чого не бачить база InMemory
echo  4  Шість циклів TDD і порожнє покриття
echo  5  Звіт про покриття: обидва набори разом
echo  6  Мутаційне тестування, близько хвилини
echo  7  Запустити API на http://localhost:5080
echo  8  Колекція Postman через Newman (спершу 7 в іншому вікні, потрібен Node.js)
echo  0  Вихід
set "N="
set /p N="Номер: "
:run
set "OUT=%TEMP%\tspp-lecture12-report"
if "%N%"=="1" dotnet test tests\Orders.UnitTests --logger "console;verbosity=normal"
if "%N%"=="2" dotnet test tests\Orders.IntegrationTests --logger "console;verbosity=normal"
if "%N%"=="3" dotnet test tests\Orders.IntegrationTests --filter "FullyQualifiedName~InMemoryLies" --logger "console;verbosity=normal"
if "%N%"=="4" dotnet test tests\Orders.UnitTests --filter "FullyQualifiedName~TddSteps|FullyQualifiedName~EmptyCoverage" --logger "console;verbosity=normal"
if "%N%"=="5" call :coverage
if "%N%"=="6" call :mutants
if "%N%"=="7" dotnet run --project src\Orders.Api -- --Demo=true --AdminKey=demo-key --urls http://localhost:5080
if "%N%"=="8" call npx --yes newman run "%ROOT%postman\orders.postman_collection.json" -e "%ROOT%postman\local.postman_environment.json"
if "%N%"=="0" exit /b
if not "%~1"=="" exit /b
goto menu

:coverage
if exist "%OUT%" rmdir /s /q "%OUT%"
dotnet tool restore >nul
dotnet test tests\Orders.UnitTests --settings coverage.runsettings --collect "XPlat Code Coverage" --results-directory "%OUT%\raw"
dotnet test tests\Orders.IntegrationTests --settings coverage.runsettings --collect "XPlat Code Coverage" --results-directory "%OUT%\raw"
dotnet reportgenerator "-reports:%OUT%\raw\**\*.xml" "-targetdir:%OUT%\html"
start "" "%OUT%\html\index.html"
exit /b

:mutants
powershell -NoProfile -ExecutionPolicy Bypass -File "%ROOT%мутанти.ps1"
exit /b
