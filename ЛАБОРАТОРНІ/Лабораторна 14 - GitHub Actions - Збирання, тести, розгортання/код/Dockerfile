# Етап 1. Збирання: тут є SDK, початковий код і пакети. У готовий образ він не потрапить.
FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src

# Спочатку лише файли проєктів і переліки версій: доки вони не змінилися, пакети беруться з кешу.
COPY Directory.Build.props ./
COPY src/Shop.Domain/Shop.Domain.csproj src/Shop.Domain/packages.lock.json src/Shop.Domain/
COPY src/Shop.Application/Shop.Application.csproj src/Shop.Application/packages.lock.json src/Shop.Application/
COPY src/Shop.Infrastructure/Shop.Infrastructure.csproj src/Shop.Infrastructure/packages.lock.json src/Shop.Infrastructure/
COPY src/Shop.Api/Shop.Api.csproj src/Shop.Api/packages.lock.json src/Shop.Api/
RUN dotnet restore src/Shop.Api --locked-mode

# Тепер код, який змінюється щодня.
COPY src/ src/
RUN dotnet publish src/Shop.Api -c Release -o /app --no-restore

# Етап 2. Запуск: лише середовище виконання й готовий застосунок.
FROM mcr.microsoft.com/dotnet/aspnet:10.0-alpine-extra AS final
LABEL org.opencontainers.image.title="Система замовлень" \
      org.opencontainers.image.description="Навчальний застосунок курсу ТСПП"
# Виправлення безпеки, які вийшли після випуску базового образу
RUN apk upgrade --no-cache
WORKDIR /app
COPY --from=build /app ./

# Користувача app створено в базовому образі; $APP_UID містить його номер.
USER $APP_UID
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --start-period=30s --start-interval=2s --retries=3 \
    CMD wget -q -O /dev/null http://127.0.0.1:8080/health/ready || exit 1
ENTRYPOINT ["dotnet", "Shop.Api.dll"]
