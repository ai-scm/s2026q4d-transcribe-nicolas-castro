# Pruebas

Los archivos están en `./media` (montada en `/media` dentro del contenedor).

```bash
docker compose up -d --build
```

## prueba.mp3 — audio corto

```bash
docker compose exec transcriptor transcribir /media/prueba.mp3
```

## maquiavelico.mp4 — video de ~5 min

```bash
docker compose exec transcriptor transcribir /media/maquiavelico.mp4
```

## mago_de_oz.mp4 — música, ~26 min

El filtro de voz descarta la voz cantada sobre instrumentos, así que hay que desactivarlo:

```bash
docker compose exec transcriptor transcribir /media/mago_de_oz.mp4 --no-vad
```

Alternativa intermedia, bajando la sensibilidad del filtro:

```bash
docker compose exec transcriptor transcribir /media/mago_de_oz.mp4 --vad-threshold 0.15
```

> Agrega `--force` para sobrescribir un `.sub` que ya exista.
