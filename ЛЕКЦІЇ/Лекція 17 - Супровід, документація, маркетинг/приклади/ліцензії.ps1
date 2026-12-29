# Дослід 4. Ліцензії всіх пакетів проєкту, разом із непрямими.
. "$PSScriptRoot/спільне.ps1"; Need dotnet '.NET SDK 10'
Title 'Крамниця: усі ліцензії з дозволеного переліку'
dotnet run tools/licenses.cs '--' src/Shop.Api/Shop.Api.csproj; "код виходу $LASTEXITCODE"
Title 'Проєкт із чотирма популярними пакетами'
dotnet run tools/licenses.cs '--' src/Licences.Demo/Licences.Demo.csproj; "код виходу $LASTEXITCODE"
