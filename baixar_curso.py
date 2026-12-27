import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).parent
TEMP = BASE / "temp"
DESTINO = "drive:Cursos/Curso 01"


def enviar_pendentes():
    """Envia o que sobrou de uma execução anterior."""
    subprocess.run(
        ["rclone", "move", str(TEMP), DESTINO,
         "--exclude", "*.part", "--exclude", "*.ytdl"],
        check=True,
    )


def main():
    TEMP.mkdir(exist_ok=True)
    enviar_pendentes()

    links = (BASE / "links.txt").read_text(encoding="utf-8-sig").splitlines()
    falhas = []

    for link in filter(None, map(str.strip, links)):
        resultado = subprocess.run([
            sys.executable, "-m", "yt_dlp",
            "--cookies-from-browser", "firefox",
            "--download-archive", str(BASE / "concluidos.txt"),
            "-o", str(TEMP / "%(title).150B [%(id)s].%(ext)s"),
            # move = copia, confere e apaga o arquivo local
            "--exec", f'after_move:rclone move {{}} "{DESTINO}"',
            link,
        ])
        if resultado.returncode != 0:
            falhas.append(link)

    print("Falharam:" if falhas else "Concluído sem erros.")
    print("\n".join(falhas))


if __name__ == "__main__":
    main()
