# preparar.ps1

Copia o FFmpeg para a pasta do projeto, baixa o rclone, instala o yt-dlp e configura o remoto `drive`.

## Antes

- Instale o Python marcando "Add Python to PATH".
- Baixe o FFmpeg em <https://www.gyan.dev/ffmpeg/builds/> e extraia dentro da pasta do projeto.
- Crie o seu `client_id` do Google: <https://rclone.org/drive/#making-your-own-client-id>

## Executar

    powershell -ExecutionPolicy Bypass -File .\preparar.ps1

A chave secreta fica salva apenas no seu computador, na configuração do rclone.
