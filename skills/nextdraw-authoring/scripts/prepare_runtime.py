"""Descarga explícita de cuatro recursos públicos. Verifica los bytes antes de escribir.
No instala ni ejecuta el paquete. No envía documentos ni acepta URLs externas.
"""
import argparse
import hashlib
from pathlib import Path
import sys
import subprocess

ORIGIN = "https://nextdraw.rubentxu.dev/"
FILES = {
    "pkg/nextdraw_wasm.js": "049c49e066230dc724e38f6c96a27dbf803cae27885f4201c8f16c662b7aca77",
    "pkg/nextdraw_wasm_bg.wasm": "b189b1925d248176c7dc3a362b70c0a62083593399912742fc783a3df860976e",
    "client/pen.mjs": "caa1fc8b124189ace4fb315b5f8b8f1dae28c87ed4563b8d9cc04624df57a301",
    "client/vocabulary.mjs": "f728591a28c6e1a7a4c05a6e03625287e081a4b247031e2dbfbdcc759c72eb19",
}


def fetch(path):
    return subprocess.run(
        ["curl", "--disable", "--fail", "--silent", "--show-error", "--max-time", "40",
         "--max-filesize", "8388608", "--proto", "=https", ORIGIN + path],
        check=True, stdout=subprocess.PIPE,
    ).stdout


def prepare(directory, download=fetch):
    if directory.exists() or directory.is_symlink():
        raise FileExistsError("Elige un directorio nuevo")
    content = {}
    for path, digest in FILES.items():
        data = download(path)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("SHA-256 inesperado para " + path + ". Usa una distribución local verificada.")
        content[path] = data
    directory.mkdir(mode=0o700)
    for path, data in content.items():
        dest = directory / path
        dest.parent.mkdir(exist_ok=True)
        with dest.open("xb") as stream:
            stream.write(data)


def verify(directory):
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("Falta la distribución. Ejecuta setup o usa NEXTDRAW_DIR.")
    for path, digest in FILES.items():
        file = directory / path
        if file.parent.is_symlink() or file.is_symlink() or not file.is_file():
            raise ValueError("Falta el recurso local regular " + path)
        if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError("SHA-256 inesperado para " + path + ". Usa una carpeta nueva.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--check", action="store_true", help="Verifica una copia existente sin red")
    args = parser.parse_args()
    try:
        (verify if args.check else prepare)(args.directory)
        print(args.directory.resolve())
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
