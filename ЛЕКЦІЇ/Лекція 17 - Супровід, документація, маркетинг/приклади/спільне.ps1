# Підключається іншими сценаріями: . "$PSScriptRoot/спільне.ps1"
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$OutputEncoding = [Text.UTF8Encoding]::new($false)
$env:DOTNET_CLI_TELEMETRY_OPTOUT = '1'
$code = Join-Path $PSScriptRoot 'код'
$logs = Join-Path ([IO.Path]::GetTempPath()) 'tspp-lecture17'
New-Item -ItemType Directory -Force $logs | Out-Null
Set-Location $code
$started = @()

function Title($text) { Write-Host "`n== $text" -ForegroundColor Cyan }
function Need($program, $hint) {
    if (-not (Get-Command $program -ErrorAction SilentlyContinue)) { Write-Host "Потрібна програма ${program}: $hint" -ForegroundColor Yellow; exit 1 }
}
function Need-Docker { Need docker 'Docker Desktop'; docker info *> $null; if ($LASTEXITCODE -ne 0) { Write-Host 'Запустіть Docker Desktop.' -ForegroundColor Yellow; exit 1 } }

# Запустити програму курсу на порту й дочекатися, поки відповість. Журнал іде у файл.
function Start-App($name, $port, $arguments = @()) {
    $address = if ($IsLinux) { "http://0.0.0.0:$port" } else { "http://localhost:$port" }
    dotnet build "src/$name" -v q --nologo | Select-String ': error ' | ForEach-Object { Write-Host $_; exit 1 }
    $dll = (dotnet msbuild "src/$name" -getProperty:TargetPath | Out-String).Trim()
    $script:started += Start-Process dotnet -ArgumentList (@("`"$dll`"") + $arguments + @('--urls', $address)) -PassThru -NoNewWindow `
        -RedirectStandardOutput (Join-Path $logs "$name.log") -RedirectStandardError (Join-Path $logs "$name.err")
    for ($i = 0; $i -lt 60; $i++) {
        $client = New-Object Net.Sockets.TcpClient
        try { $client.Connect('localhost', $port); return } catch { Start-Sleep -Milliseconds 500 } finally { $client.Dispose() }
    }
    Write-Host "$name не відповідає, журнал: $logs" -ForegroundColor Yellow; Stop-Apps; exit 1
}
function Stop-Apps { foreach ($p in $script:started) { if (-not $p.HasExited) { $p.Kill() } }; $script:started = @() }
