# Asistente RAG de contratación laboral (Perú)

Proyecto para explicar derechos laborales y cuándo aplican (o no) las figuras del régimen
privado, con respuestas citadas a artículos oficiales.

**Estado:** fase 0. Corpus inicial, chunking por artículo, recuperación BM25 con stemming
y set de evaluación. Todavía no hay generación de respuestas ni interfaz.

## Alcance

Se toma "contrataciones" como contratación laboral:

- Suspensión del contrato (perfecta e imperfecta), causas y efectos.
- Caso fortuito, fuerza mayor y medidas por el Fenómeno El Niño (FEN).
- Extinción, período de prueba y despido (en lo que está en el corpus).

Fuera del corpus por ahora: régimen público (CAS / Servir), contratación pública del Estado,
CTS, vacaciones (DL 713) y otras normas complementarias. Las preguntas sobre esos temas
deben responder "no encuentro esto en las normas cargadas".

## Fuentes

| ID | Norma | Fuente | Notas |
|---|---|---|---|
| `lpcl` | TUO de la Ley de Productividad y Competitividad Laboral, DS 003-97-TR | Copia del Congreso: https://www2.congreso.gob.pe/sicr/cendocbib/con4_uibd.nsf/BE35EA4B0DF56C0A05257E2200538D4C/$FILE/1_DECRETO_SUPREMO_003_27_03_1997.pdf | Texto de 1997 con concordancias. **Verificar la versión consolidada vigente antes de usarla en producción.** |
| `fen2026` | DS 025-2026-TR, medidas laborales ante el FEN 2026-2027 | El Peruano: https://busquedas.elperuano.pe/dispositivo/NL/2580520-2 | Publicado el 02/12/2026. Aplica solo al régimen laboral privado (art. 3). |

Los textos originales están en `data/raw/` y el texto extraído en `data/txt/`.

## Estructura

```
data/raw/            PDF y HTML originales (no editar)
data/txt/            texto extraído
data/chunks.jsonl    un fragmento por artículo (generado, no se versiona)
src/chunk_laws.py    divide las normas por artículo
src/retrieve.py      BM25 con stemming opcional (Snowball en español, nltk)
src/eval_retrieval.py mide la recuperación con y sin stemming
eval/questions.jsonl preguntas con los artículos que deben recuperarse
```

## Cómo correrlo

Requiere Python 3.12 o superior y [uv](https://docs.astral.sh/uv/). No hace falta activar el entorno virtual:
`uv run` usa `.venv` del proyecto.

```bash
uv sync
uv run python src/chunk_laws.py
uv run python src/eval_retrieval.py
```

## Resultados de recuperación

| Modo | hit@3 | hit@5 | MRR |
|---|---|---|---|
| BM25 base | 0.53 | 0.63 | 0.40 |
| BM25 + stemming | 0.68 | 0.74 | 0.53 |

Las preguntas: 19 en alcance y 3 fuera de alcance. Con stemming, 7 preguntas mejoran o entran al top 5
(q02, q04, q10, q11, q13, q14, q15). Dos empeoran: q05 baja de la posición 2 a la 3, y q12 sale del top 5.

### Fallas que siguen abiertas

1. **Sustantivo y verbo no coinciden.** "suspender" queda como `suspend`, pero "suspensión" queda como `suspension` (q01, q02, q08).
2. **Vocabulario distinto.** La pregunta sobre suspensión perfecta recupera el art. 15 en vez del art. 11, porque el art. 11 dice "imperfecto" (q01).
3. **Paráfrasis.** "extingue" no coincide con "extinción" (q17). En q12, "llegan tarde" y "sancionar" no aparecen en el art. 5 del decreto, que dice "tolerancia en el ingreso" y "falta disciplinaria".
4. **Fuera de alcance sin salida.** Las preguntas fuera del corpus obtienen scores de 4.5 a 6.6. Con BM25 no hay un umbral claro para decir "no lo sé".

### Siguientes pasos

1. ~~Stemming español (Snowball) y medir el cambio.~~ Hecho en `feature/recuperacion-stemming`.
2. Embeddings multilingües (`multilingual-e5` o `bge-m3`) y búsqueda híbrida con RRF.
3. Reranker sobre el top 20.
4. Generación con citas al artículo y regla de "no encontrado" calibrada con el set de evaluación.
5. Módulos aparte: régimen público y contratación pública.

## Aviso

Esta herramienta explica normas y no reemplaza una asesoría legal. Antes de aplicar una medida laboral,
verificar la versión vigente de cada norma y el caso concreto con un abogado o con la Autoridad
Administrativa de Trabajo.
