$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
Set-Location -LiteralPath $PSScriptRoot

function Copiar-Exe($nome) {
    if (Test-Path ".\$nome") { return }
    $achado = Get-ChildItem -Recurse -Filter $nome | Select-Object -First 1
    if (-not $achado) { throw "$nome nao encontrado. Extraia o FFmpeg dentro desta pasta." }
    Copy-Item -LiteralPath $achado.FullName -Destination .
}

Write-Host "1/4 FFmpeg..."
Copiar-Exe "ffmpeg.exe"
Copiar-Exe "ffprobe.exe"

Write-Host "2/4 rclone..."
if (-not (Test-Path ".\rclone.exe")) {
    Invoke-WebRequest -UseBasicParsing "https://downloads.rclone.org/rclone-current-windows-amd64.zip" -OutFile "rclone.zip"
    Expand-Archive "rclone.zip" -DestinationPath "rclone_tmp" -Force
    Copiar-Exe "rclone.exe"
    Remove-Item "rclone.zip", "rclone_tmp" -Recurse -Force
}

Write-Host "3/4 Pacotes do Python..."
python -m pip install -U "yt-dlp[default]"
if ($LASTEXITCODE -ne 0) { throw "Falha no pip." }

Write-Host "4/4 Google Drive..."
if ((.\rclone.exe listremotes) -notcontains "drive:") {
    Write-Host "Crie antes o seu client_id: https://rclone.org/drive/#making-your-own-client-id"
    $id = Read-Host "client_id"
    $chave = Read-Host "client_secret"
    .\rclone.exe config create drive drive scope=drive client_id="$id" client_secret="$chave"
}
.\rclone.exe lsd drive:
if ($LASTEXITCODE -ne 0) { throw "Sem acesso ao Drive. Rode: .\rclone.exe config reconnect drive:" }

Write-Host "Pronto. De dois cliques em iniciar.bat"
