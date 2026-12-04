import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

from .config import Config
from .segmenter import segment
from .transcriber import Transcriber
from .writer import SubWriter


def main() -> int:
    parser = argparse.ArgumentParser(prog="transcribir", description="Transcribe .mp4/.mp3 a subtítulos .sub")
    parser.add_argument("archivo", type=Path)
    parser.add_argument("--force", action="store_true", help="sobrescribir el .sub si existe")
    parser.add_argument("--language")
    parser.add_argument("--model")
    args = parser.parse_args()

    src: Path = args.archivo
    if not src.is_file():
        print(f"Error: no existe el archivo {src}", file=sys.stderr)
        return 2
    if src.suffix.lower() not in (".mp4", ".mp3"):
        print("Error: la extensión debe ser .mp4 o .mp3", file=sys.stderr)
        return 2

    out = src.with_suffix(".sub")
    if out.exists() and not args.force:
        if sys.stdin.isatty():
            if input(f"{out} ya existe. ¿Sobrescribir? [s/N] ").strip().lower() != "s":
                print("Cancelado.")
                return 1
        else:
            print(f"Error: {out} ya existe. Usa --force para sobrescribir.", file=sys.stderr)
            return 1

    config = Config()
    if args.language:
        config.language = args.language
    if args.model:
        config.model = args.model

    try:
        with tempfile.TemporaryDirectory() as tmp:
            chunks = segment(src, Path(tmp), config.chunk_seconds)
            transcriber = Transcriber(config)
            with SubWriter(out) as writer:
                for i, (path, offset) in enumerate(chunks, 1):
                    print(f"Trozo {i} de {len(chunks)}", file=sys.stderr)
                    writer.write(transcriber.transcribe(path, offset))
    except subprocess.CalledProcessError as e:
        print(f"Error en ffmpeg: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Interrumpido.", file=sys.stderr)
        return 130

    print(f"Listo: {out}")
    return 0
