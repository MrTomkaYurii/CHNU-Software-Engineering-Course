# syntax=docker/dockerfile:1
# Один файл для обох програм:  docker build --build-arg PROJECT=Shop.Worker -t shop-worker:1.0 .

FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
ARG PROJECT=Shop.Api
WORKDIR /app
COPY Directory.Build.props .
COPY src/Shop.Core/Shop.Core.csproj src/Shop.Core/packages.lock.json src/Shop.Core/
COPY src/$PROJECT/$PROJECT.csproj src/$PROJECT/packages.lock.json src/$PROJECT/
RUN dotnet restore src/$PROJECT --locked-mode
COPY src/Shop.Core src/Shop.Core
COPY src/$PROJECT src/$PROJECT
RUN dotnet publish src/$PROJECT -c Release -o /out --no-restore -p:UseAppHost=false \
 && mv /out/$PROJECT.dll /out/app.dll \
 && mv /out/$PROJECT.runtimeconfig.json /out/app.runtimeconfig.json \
 && mv /out/$PROJECT.deps.json /out/app.deps.json

FROM mcr.microsoft.com/dotnet/aspnet:10.0-noble-chiseled
WORKDIR /app
COPY --from=build /out .
USER $APP_UID
EXPOSE 8080
ENTRYPOINT ["dotnet", "app.dll"]
