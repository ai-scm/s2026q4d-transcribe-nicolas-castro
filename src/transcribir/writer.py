import os
from collections.abc import Iterable
from pathlib import Path


def _ts(seconds: float) -> str:
    cs = int(round(seconds * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h:02d}:{m:02d}:{s:02d}.{cs:02d}"


class SubWriter:
    """Escribe SubViewer 2.0 de forma incremental en <salida>.tmp y renombra al cerrar bien."""

    def __init__(self, path: Path):
        self.path = path
        self.tmp = path.with_name(path.name + ".tmp")
        self._f = None
        self.count = 0

    def __enter__(self):
        self._f = open(self.tmp, "w", encoding="utf-8")
        return self

    def write(self, segments: Iterable[tuple[float, float, str]]) -> None:
        for start, end, text in segments:
            self._f.write(f"{_ts(start)},{_ts(end)}\n{text}\n\n")
            self.count += 1
        self._f.flush()

    def __exit__(self, exc_type, exc, tb):
        self._f.close()
        if exc_type is None:
            os.replace(self.tmp, self.path)
        else:
            self.tmp.unlink(missing_ok=True)
        return False
