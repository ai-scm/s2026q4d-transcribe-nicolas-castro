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
    parser.add_argument("--no-vad", action="store_true", help="desactivar el filtro de voz (útil para música)")
    parser.add_argument("--vad-threshold", type=float)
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
    if args.no_vad:
        config.vad_filter = False
    if args.vad_threshold is not None:
        config.vad_threshold = args.vad_threshold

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

    if writer.count == 0:
        print("Aviso: no se detectó voz; el .sub quedó vacío. Prueba --no-vad o un --vad-threshold menor.", file=sys.stderr)
    print(f"Listo: {out} ({writer.count} segmentos)")
    return 0
