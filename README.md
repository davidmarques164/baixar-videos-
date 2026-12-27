# vigiar.py

Vigia a pasta Downloads. Cada vídeo novo (`.mp4` ou `.webm`) é enviado à pasta do módulo escolhido no Drive, renomeado como `01 video`, `02 video` etc., e apagado do PC após o envio.

O script **não baixa nada**: você baixa pelo botão oficial do site.

**Atenção:** enquanto estiver aberto, qualquer vídeo novo em Downloads será enviado.

## Preparação (Windows)

```
winget install Python.Python.3.13
winget install Rclone.Rclone
```

Feche e reabra o terminal, rode `rclone config` e crie um remoto do tipo **drive** com o nome `drive`.

Nunca envie ao repositório o `rclone.conf`, cookies ou senhas.

## Uso

1. Ajuste `RAIZ` e `MODULOS` no código.
2. Rode `python vigiar.py` e escolha o módulo.
3. Baixe os vídeos na ordem, um por vez.
4. Use `Ctrl+C` para sair ou trocar de módulo.
