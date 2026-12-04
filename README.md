# s2026q4d-transcribe-nicolas-castro

Ejercicio de transcribir audio a texto.

## Herramientas

- **uv**: gestor de paquetes de Python.
- **Whisper**: modelo de transcripción de OpenAI, cargado desde Hugging Face (usamos [faster-whisper](https://github.com/SYSTRAN/faster-whisper)).
- **ffmpeg**: extrae y segmenta el audio de los videos.

## Paso a paso

### 1. Instalar dependencias

Instalar uv en el PC y la librería `faster-whisper`, que es la que usaremos. También instalar **ffmpeg** en el PC para poder segmentar los videos; no es una librería de Python, así que no se instala con uv.

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
sudo apt install ffmpeg
```

### 2. Crear el proyecto con uv

Se crea el proyecto con uv, en este caso llamado `transcribir`. Se genera `pyproject.toml`, que es como un `package.json`, y uv es un símil de npm. También se genera `uv.lock` para fijar las versiones de las librerías que se usarán.

```bash
uv init --package transcribir
uv add faster-whisper
```

### 3. Generar los archivos dentro de `src/transcribir`

| Archivo | Función |
|---|---|
| `config.py` | Lee la configuración de variables de entorno con valores por defecto. |
| `segmenter.py` | Con ffmpeg extrae el audio (mono, 16 kHz) y lo parte en trozos WAV. |
| `transcriber.py` | Carga el modelo Whisper una vez y transcribe cada trozo sumando su offset. |
| `writer.py` | Escribe los segmentos en formato SubViewer 2.0 (`.sub`) de forma incremental. |
| `cli.py` | Punto de entrada: valida el archivo, une todo y muestra el progreso. |

### 4. Docker

- `Dockerfile`: imagen `python:3.12-slim` con ffmpeg y uv; descarga el modelo durante el build.
- `docker-compose.yaml`: servicio `transcriptor` con la carpeta `./media` montada en `/media`.

```bash
docker compose up -d --build
```

## Uso

```bash
docker compose exec transcriptor transcribir /media/<archivo>.mp4 [opciones]
```

Acepta `.mp4` y `.mp3`. La salida es el mismo archivo con extensión `.sub`.

| Opción | Descripción |
|---|---|
| `--force` | Sobrescribe el `.sub` si ya existe. |
| `--language` | Idioma (por defecto `es`). |
| `--model` | Modelo de Whisper (por defecto `small`). |
| `--no-vad` | Desactiva el filtro de voz (útil para música). |
| `--vad-threshold` | Sensibilidad del filtro de voz (por defecto `0.5`; más bajo = detecta más). |

## Configuración (variables de entorno)

| Variable | Por defecto |
|---|---|
| `WHISPER_MODEL` | `small` |
| `WHISPER_LANGUAGE` | `es` |
| `WHISPER_DEVICE` | `cpu` |
| `WHISPER_COMPUTE_TYPE` | `int8` |
| `CHUNK_SECONDS` | `600` |
| `CPU_THREADS` | `0` (automático) |
| `VAD_FILTER` | `true` |
| `VAD_THRESHOLD` | `0.5` |
| `MEM_LIMIT` | `4g` (límite de memoria del contenedor) |

Los ejemplos de ejecución están en [PRUEBAS.md](PRUEBAS.md).
