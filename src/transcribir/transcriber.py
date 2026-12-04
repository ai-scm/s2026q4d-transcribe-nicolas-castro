from collections.abc import Iterator
from pathlib import Path

from faster_whisper import WhisperModel

from .config import Config


class Transcriber:
    def __init__(self, config: Config):
        self.language = config.language
        self.model = WhisperModel(
            config.model,
            device=config.device,
            compute_type=config.compute_type,
            cpu_threads=config.cpu_threads,
        )

    def transcribe(self, path: Path, offset: float) -> Iterator[tuple[float, float, str]]:
        segments, _ = self.model.transcribe(str(path), language=self.language, vad_filter=True)
        for s in segments:
            text = s.text.strip()
            if text:
                yield s.start + offset, s.end + offset, text
