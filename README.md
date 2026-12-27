# mover.py

Reorganiza arquivos que **já estão** no Google Drive: move cada um pelo ID para a pasta de destino e renomeia. Não cria cópias.

## Preparação (Windows)

```
winget install Python.Python.3.13
winget install Rclone.Rclone
```

Feche e reabra o terminal, rode `rclone config` e crie um remoto do tipo **drive** com o nome `drive`.

Nunca envie ao repositório o `rclone.conf`, cookies ou senhas.

## Uso

1. Preencha `BASE` e `PLANO` com seus IDs e destinos.
2. Simule: `python mover.py --teste`
3. Execute: `python mover.py`

Não publique o script preenchido com seus IDs.
