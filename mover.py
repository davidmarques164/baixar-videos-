import subprocess
import sys

BASE = "drive:Cursos/Curso 01"

# Preencha com o ID de cada arquivo (o trecho do link depois de /d/)
PLANO = {
    f"{BASE}/01 Modulo": [
        ("ID_DO_ARQUIVO_01", "01 video.webm"),
        ("ID_DO_ARQUIVO_02", "02 video.webm"),
    ],
    f"{BASE}/02 Modulo": [
        ("ID_DO_ARQUIVO_03", "01 video.webm"),
        ("ID_DO_ARQUIVO_04", "02 material.tex"),
    ],
}

teste = ["--dry-run"] if "--teste" in sys.argv else []

for pasta, arquivos in PLANO.items():
    for file_id, nome in arquivos:
        r = subprocess.run(["rclone", "backend", "moveid", "drive:",
                            file_id, f"{pasta}/{nome}", *teste])
        print("OK   " if r.returncode == 0 else "FALHA", nome)
