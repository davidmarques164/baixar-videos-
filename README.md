# baixar_curso.py

Lê os links de `links.txt` (um por linha), baixa cada vídeo com o yt-dlp, envia ao Google Drive e apaga o arquivo local **somente se o envio der certo**. A exclusão não passa pela lixeira.

## Limites

- Use apenas com conteúdo que você tem permissão para baixar.
- Não use em plataformas cujos termos vetam download automatizado (o Coursera é uma delas).
- Não funciona com vídeos protegidos por DRM.

## Preparação (Windows)

```
winget install Python.Python.3.13
winget install Rclone.Rclone
```

Feche e reabra o terminal, rode `rclone config` e crie um remoto do tipo **drive** com o nome `drive`.

Nunca envie ao repositório o `rclone.conf`, cookies ou senhas.

Também instale:

```
pip install -U "yt-dlp[default]"
winget install Gyan.FFmpeg
```

## Uso

1. Faça login no site pelo Firefox.
2. Crie `links.txt` na pasta do script.
3. Ajuste `DESTINO` no código.
4. Rode `python baixar_curso.py`.
