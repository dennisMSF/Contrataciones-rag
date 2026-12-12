"""Divide las normas en fragmentos por artículo.

Uso: python3 src/chunk_laws.py
Lee data/txt/*.txt y escribe data/chunks.jsonl (un fragmento por artículo).

Regla de parsing: un encabezado de artículo solo se acepta si su número es
el siguiente esperado (1, 2, 3...). Así se ignoran referencias cruzadas como
"Artículo 24 se producirá..." que aparecen al inicio de línea en el PDF.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
TXT = ROOT / "data" / "txt"
OUT = ROOT / "data" / "chunks.jsonl"

# (doc_id, nombre de la norma, archivo de texto, marcador donde empieza el articulado)
DOCS = [
    ("lpcl", "TUO de la LPCL (DS 003-97-TR)",
     "ds003-97-tr_tuo_lpcl.txt", "TITULO PRELIMINAR"),
    ("fen2026", "DS 025-2026-TR (medidas laborales ante El Niño 2026-2027)",
     "ds025-2026-tr_elperuano.txt", "Artículo 1.-"),
]

HEADER = re.compile(r"^Artículo\s+(\d+)\s*\.\s*-?\s*(.*)$")
CHAPTER = re.compile(r"^(TITULO|TÍTULO|CAPITULO|CAPÍTULO)\b")
END_OF_ARTICLES = re.compile(r"^(DISPOSICI\w*|Disposici\w*|Regístrese|REGÍSTRESE)")


def parse(doc_id: str, norm: str, path: pathlib.Path, start_marker: str):
    lines = path.read_text(encoding="utf-8").splitlines()
    start = next(i for i, l in enumerate(lines) if start_marker in l)

    chunks, current, chapter, expected = [], None, "", 1
    for raw in lines[start:]:
        s = raw.replace("\f", "").strip()
        if not s or s.startswith("CONCORDANCIA"):
            continue
        if END_OF_ARTICLES.match(s) and current is not None:
            break
        if CHAPTER.match(s):
            chapter = re.sub(r"\s+", " ", s)
            continue
        m = HEADER.match(s)
        if m and int(m.group(1)) == expected:
            if current:
                chunks.append(current)
            current = {"article": expected, "chapter": chapter, "lines": [s]}
            expected += 1
        elif current is not None:
            current["lines"].append(s)
    if current:
        chunks.append(current)

    out = []
    for c in chunks:
        text = re.sub(r"\s+", " ", " ".join(c["lines"])).strip()
        out.append({
            "id": f"{doc_id}:art{c['article']}",
            "doc": doc_id,
            "norm": norm,
            "article": c["article"],
            "chapter": c["chapter"],
            "text": text,
            "source": path.name,
        })
    return out


def main():
    all_chunks = []
    for doc_id, norm, fname, marker in DOCS:
        chunks = parse(doc_id, norm, TXT / fname, marker)
        nums = [c["article"] for c in chunks]
        missing = sorted(set(range(1, max(nums) + 1)) - set(nums))
        print(f"{doc_id}: {len(chunks)} artículos (1..{max(nums)}), faltantes: {missing or 'ninguno'}")
        all_chunks.extend(chunks)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as f:
        for c in all_chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    print(f"escrito: {OUT} ({len(all_chunks)} fragmentos)")


if __name__ == "__main__":
    main()
