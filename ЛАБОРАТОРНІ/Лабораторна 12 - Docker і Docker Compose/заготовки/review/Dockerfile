FROM mcr.microsoft.com/dotnet/sdk:latest
ENV Jwt__Key=nadto-sekretnyi-kliuch-mahazynu-2026
ENV Bank__CallbackKey=bank-2026
COPY . .
RUN dotnet restore src/Shop.Api
RUN dotnet build src/Shop.Api
RUN dotnet publish src/Shop.Api -c Release -o out
EXPOSE 5080
CMD dotnet out/Shop.Api.dll
