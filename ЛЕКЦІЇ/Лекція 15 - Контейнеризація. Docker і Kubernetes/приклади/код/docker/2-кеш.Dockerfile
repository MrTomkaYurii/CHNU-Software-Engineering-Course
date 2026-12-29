FROM mcr.microsoft.com/dotnet/sdk:10.0
WORKDIR /app
COPY Directory.Build.props .
COPY src/Shop.Core/Shop.Core.csproj src/Shop.Core/
COPY src/Shop.Api/Shop.Api.csproj src/Shop.Api/
RUN dotnet restore src/Shop.Api
COPY src src
RUN dotnet publish src/Shop.Api -c Release -o out --no-restore
ENTRYPOINT ["dotnet", "out/Shop.Api.dll"]
