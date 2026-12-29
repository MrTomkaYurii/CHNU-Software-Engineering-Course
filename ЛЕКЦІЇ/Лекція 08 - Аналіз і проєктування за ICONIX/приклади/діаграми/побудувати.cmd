@echo off
chcp 65001 >nul
cd /d "%~dp0"
set T=%USERPROFILE%\.tspp-tools
if not exist "%T%\plantuml.jar" (
  echo PlantUML не встановлено. Вставте текст файлу .puml на https://www.plantuml.com/plantuml
  pause
  exit /b 1
)
for /d %%j in ("%T%\jre\*") do set J=%%j\bin\java.exe
for /d %%g in ("%T%\gv2\*") do set V=%%g\bin\dot.exe
"%J%" -Dfile.encoding=UTF-8 -jar "%T%\plantuml.jar" -charset UTF-8 -graphvizdot "%V%" -tpng *.puml
echo Готово: файли .png поруч.
pause
