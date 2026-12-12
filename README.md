# Asistente RAG de contratación laboral (Perú)

Proyecto para explicar derechos laborales y cuándo aplican (o no) las figuras del régimen
privado, con respuestas citadas a artículos oficiales.

**Estado:** fase 0. Corpus inicial, chunking por artículo, recuperación BM25 de línea base y set de evaluación.
Todavía no hay generación de respuestas ni interfaz.

## Alcance

Se toma "contrataciones" como contratación laboral:

- Suspensión del contrato (perfecta e imperfecta), causas y efectos.
- Caso fortuito, fuerza mayor y medidas por el Fenómeno El Niño (FEN).
- Extinción, período de prueba y despido (en lo que está en el corpus).

Fuera del corpus por ahora: régimen público (CAS / Servir), contratación pública del Estado
y CTS, vacaciones (DL 713) y otras normas complementarias. Las preguntas sobre esos temas
deben responder "no encuentro esto en las normas cargadas".

## Fuentes

| ID | Norma | Fuente | Notas |
|---|---|---|---|
| `lpcl` | TUO de la Ley de Productividad y Competitividad Laboral, DS 003-97-TR | Copia del Congreso: https://www2.congreso.gob.pe/sicr/cendocbib/con4_uibd.nsf/BE35EA4B0DF56C0A05257E2200538D4C/$FILE/1_DECRETO_SUPREMO_003_27_03_1997.pdf | Texto de 1997 con concordancias. **Verificar la versión consolidada vigente antes de usarla en producción.** |
| `fen2026` | DS 025-2026-TR, medidas laborales ante el FEN 2026-2027 | El Peruano: https://busquedas.elperuano.pe/dispositivo/NL/2580520-2 | Publicado el 02/12/2026. Aplica solo al régimen laboral privado (art. 3). |

Los textos originales están en `data/raw/` y el texto extraído en `data/txt/`.

## Estructura

```
data/raw/         PDF y HTML originales (no editar)
data/txt/         texto extraído
data/chunks.jsonl un fragmento por artículo (generado)
src/chunk_laws.py divide las normas por artículo
src/retrieve.py   BM25 sin dependencias
src/eval_retrieval.py mide la recuperación
eval/questions.jsonl preguntas con los artículos que deben recuperarse
```

## Cómo correrlo

Requiere Python 3.10 o superior. No hay dependencias externas todavía.

```bash
python3 src/chunk_laws.py
python3 src/eval_retrieval.py
```

## Resultado de la línea base (BM25)

| Métrica | Valor |
|---|---|
| hit@3 | 10/19 = 0.53 |
| hit@5 | 12/19 = 0.63 |
| MRR | 0.40 |

Las 22 preguntas: 19 en alcance y 3 fuera de alcance.

### Fallas observadas

1. **Sin normalización morfológica.** "suspender", "suspende" y "suspensión" son tokens distintos (q08, q09).
2. **Vocabulario que no coincide.** La pregunta sobre suspensión perfecta recupera el art. 15 y no el art. 11, porque el art. 11 usa "imperfecto", no "perfecta" (q01, q02).
3. **Paráfrasis.** "extingue" no coincide con "extinción" (q17), y "comunicar" no aparece en el artículo esperado (q13).
4. **Fuera de alcance sin salida.** Las preguntas fuera del corpus obtienen scores de 5.1 a 7.5. Con BM25 no hay un umbral obvio para decir "no lo sé".

### Siguientes pasos

1. Stemming español (Snowball) y medir el cambio.
2. Embeddings multilingües (`multilingual-e5` o `bge-m3`) y búsqueda híbrida con RRF.
3. Reranker sobre el top 20.
4. Generación con citas al artículo y regla de "no encontrado" calibrada con el set de evaluación.
5. Módulos aparte: régimen público y contratación pública.

## Aviso

Esta herramienta explica normas y no reemplaza una asesoría legal. Antes de aplicar una medida laboral,
verificar la versión vigente de cada norma y el caso concreto con un abogado o con la Autoridad
Administrativa de Trabajo.
