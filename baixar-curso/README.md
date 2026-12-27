# baixar_curso.py

Janela que baixa vídeos com o yt-dlp, envia ao Google Drive e apaga o arquivo local **somente se o envio der certo**. A exclusão não passa pela lixeira.

## Arquivos

| Arquivo | Função | Documentação |
|---|---|---|
| `baixar_curso.py` | Programa principal | este README |
| `preparar.ps1` | Preparação no Windows | [README-preparar.md](README-preparar.md) |
| `iniciar.bat` | Abre o programa | [README-iniciar.md](README-iniciar.md) |
| `copiar_aula.js` | Botão de favoritos | [README-copiar_aula.md](README-copiar_aula.md) |

## Limites

- Use apenas com conteúdo que você tem permissão para baixar.
- Não use em plataformas cujos termos vetam download automatizado (o Coursera é uma delas).
- Não funciona com vídeos protegidos por DRM.

## Uso

1. Faça login no site pelo Firefox.
2. Abra o `iniciar.bat`.
3. Em **Escolher ou criar pasta**, defina o destino no Drive.
4. Copie o link de um vídeo ou use **Adicionar link**.

A captura automática aceita links `.mp4`, `.webm`, `.m3u8`, do YouTube ou do botão de favoritos. Nomes repetidos na pasta recebem `(2)`. Downloads pendentes ficam em `fila.json`; use **Tentar de novo** ou **Remover**.

Nunca envie ao repositório o `rclone.conf`, cookies, chaves ou links assinados.
