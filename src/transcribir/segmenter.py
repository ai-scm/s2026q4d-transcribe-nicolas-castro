import subprocess
from pathlib import Path


def segment(src: Path, out_dir: Path, chunk_seconds: int) -> list[tuple[Path, float]]:
    """Extrae el audio (mono, 16 kHz) y lo parte en trozos WAV. Devuelve (ruta, offset)."""
    pattern = out_dir / "chunk_%05d.wav"
    subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(src), "-vn", "-ac", "1", "-ar", "16000",
            "-f", "segment", "-segment_time", str(chunk_seconds),
            "-reset_timestamps", "1", str(pattern),
        ],
        check=True,
    )
    chunks = sorted(out_dir.glob("chunk_*.wav"))
    return [(p, float(i * chunk_seconds)) for i, p in enumerate(chunks)]
