import subprocess
import time
from pathlib import Path

DOWNLOADS = Path.home() / "Downloads"
RAIZ = "drive:Cursos/Curso 01"
MODULOS = {
    "1": "01 Modulo",
    "2": "02 Modulo",
    "3": "03 Modulo",
}


def videos():
    return {p for p in DOWNLOADS.iterdir() if p.suffix.lower() in (".mp4", ".webm")}


def terminou(p):
    if p.with_name(p.name + ".part").exists():  # Firefox ainda baixando
        return False
    tamanho = p.stat().st_size
    time.sleep(5)
    return tamanho > 0 and p.stat().st_size == tamanho


destino = f"{RAIZ}/{MODULOS[input('Módulo (1, 2 ou 3): ').strip()]}"
subprocess.run(["rclone", "mkdir", destino], check=True)
lista = subprocess.run(["rclone", "lsf", destino, "--files-only"],
                       capture_output=True, text=True, encoding="utf-8", check=True)
numero = len(lista.stdout.splitlines()) + 1
ignorar = videos()  # o que já estava na pasta não é tocado

print("Vigiando Downloads. Ctrl+C para sair ou trocar de módulo.")
while True:
    for p in sorted(videos() - ignorar, key=lambda x: x.stat().st_mtime):
        if not terminou(p):
            continue
        nome = f"{numero:02d} video{p.suffix.lower()}"
        r = subprocess.run(["rclone", "moveto", str(p), f"{destino}/{nome}"])
        if r.returncode == 0:
            print("Enviado:", nome)
            numero += 1
        else:
            print("Falhou, arquivo mantido:", p)
            ignorar.add(p)
    time.sleep(2)
