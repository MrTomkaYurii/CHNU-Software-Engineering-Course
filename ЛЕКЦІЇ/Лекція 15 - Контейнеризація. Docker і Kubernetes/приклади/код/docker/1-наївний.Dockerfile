FROM mcr.microsoft.com/dotnet/sdk:10.0
WORKDIR /app
COPY . .
RUN dotnet publish src/Shop.Api -c Release -o out
CMD dotnet out/Shop.Api.dll
