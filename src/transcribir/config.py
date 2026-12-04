import os
from dataclasses import dataclass, field


def _env(name: str, default: str) -> str:
    return os.environ.get(name, default)


@dataclass
class Config:
    model: str = field(default_factory=lambda: _env("WHISPER_MODEL", "small"))
    language: str = field(default_factory=lambda: _env("WHISPER_LANGUAGE", "es"))
    device: str = field(default_factory=lambda: _env("WHISPER_DEVICE", "cpu"))
    compute_type: str = field(default_factory=lambda: _env("WHISPER_COMPUTE_TYPE", "int8"))
    chunk_seconds: int = field(default_factory=lambda: int(_env("CHUNK_SECONDS", "600")))
    cpu_threads: int = field(default_factory=lambda: int(_env("CPU_THREADS", "0")))  # 0 = automático
    vad_filter: bool = field(default_factory=lambda: _env("VAD_FILTER", "true").lower() in ("1", "true", "yes", "si"))
    vad_threshold: float = field(default_factory=lambda: float(_env("VAD_THRESHOLD", "0.5")))
