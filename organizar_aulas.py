import re
import subprocess
from pathlib import Path

DOWNLOADS = Path.home() / "Downloads"
RAIZ = "drive:Cursos/Curso 01"


def limpar(nome):
    return re.sub(r'[<>:"/\\|?*]', "-", nome).strip(" .")


def videos():
    return {p for p in DOWNLOADS.iterdir() if p.suffix.lower() in (".mp4", ".webm")}


while True:
    modulo = limpar(input("\nMódulo (ex: 01 Modulo) ou Enter p/ sair: "))
    if not modulo:
        break

    while True:
        aula = limpar(input("Aula (ex: 01 video) ou Enter p/ trocar módulo: "))
        if not aula:
            break

        antes = videos()
        input("Baixe o vídeo e pressione Enter quando o download TERMINAR...")
        novos = videos() - antes

        if len(novos) != 1:
            print(f"Esperava 1 vídeo novo, encontrei {len(novos)}. Nada foi enviado.")
            continue

        arquivo = novos.pop()
        destino = f"{RAIZ}/{modulo}/{aula}{arquivo.suffix.lower()}"
        # moveto cria as pastas, envia e só então apaga o arquivo local
        r = subprocess.run(["rclone", "moveto", str(arquivo), destino, "--progress"])
        print("Enviado." if r.returncode == 0 else f"Falhou. Arquivo mantido: {arquivo}")
