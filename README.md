# organizar_aulas.py

Pergunta o módulo e o nome da aula, espera você baixar o vídeo pelo botão oficial do site e envia o arquivo novo da pasta Downloads para `Curso/Módulo/Aula` no Google Drive. Apaga o arquivo local só após o envio.

O script **não baixa nada** por conta própria.

## Preparação (Windows)

```
winget install Python.Python.3.13
winget install Rclone.Rclone
```

Feche e reabra o terminal, rode `rclone config` e crie um remoto do tipo **drive** com o nome `drive`.

Nunca envie ao repositório o `rclone.conf`, cookies ou senhas.

## Uso

1. Ajuste `RAIZ` no código.
2. Rode `python organizar_aulas.py`.
3. Informe o módulo (`01 Modulo`) e a aula (`01 video`).
4. Baixe o vídeo e pressione Enter quando terminar.
