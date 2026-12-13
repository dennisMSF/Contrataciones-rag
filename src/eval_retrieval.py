"""Evalúa la recuperación contra eval/questions.jsonl, con y sin stemming.

Métricas (solo preguntas con fragmentos esperados):
  hit@k : al menos un fragmento esperado aparece en el top k
  MRR   : promedio de 1/posición del primer fragmento esperado
Las preguntas con gold vacío están fuera de alcance: se muestra el top-1 y su score.
"""
import json
import pathlib

from retrieve import BM25

ROOT = pathlib.Path(__file__).resolve().parent.parent
K = 5


def load_jsonl(path):
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def evaluate(chunks, questions, stem):
    ids = [c["id"] for c in chunks]
    index = BM25([c["text"] for c in chunks], stem=stem)
    in_scope = [q for q in questions if q["gold"]]
    rows = {}
    for q in in_scope:
        ranked = [ids[i] for i, _ in index.rank(q["question"], K)]
        first = next((pos for pos, cid in enumerate(ranked, 1) if cid in q["gold"]), None)
        rows[q["id"]] = (ranked, first)
    n = len(in_scope)
    hit3 = sum(1 for _, first in rows.values() if first and first <= 3)
    hit5 = sum(1 for _, first in rows.values() if first)
    mrr = sum(1 / first for _, first in rows.values() if first) / n
    return {"hit3": hit3 / n, "hit5": hit5 / n, "mrr": mrr,
            "rows": rows, "index": index, "ids": ids}


def fmt(pos):
    return str(pos) if pos else "-"


def main():
    chunks = load_jsonl(ROOT / "data" / "chunks.jsonl")
    questions = load_jsonl(ROOT / "eval" / "questions.jsonl")
    known = {c["id"] for c in chunks}
    for q in questions:
        bad = [g for g in q["gold"] if g not in known]
        if bad:
            raise SystemExit(f"{q['id']}: fragmentos esperados inexistentes {bad}")

    base = evaluate(chunks, questions, stem=False)
    stem = evaluate(chunks, questions, stem=True)

    print(f"{'Modo':<22}{'hit@3':>7}{'hit@5':>7}{'MRR':>7}")
    for label, r in (("BM25 base", base), ("BM25 + stemming", stem)):
        print(f"{label:<22}{r['hit3']:>7.2f}{r['hit5']:>7.2f}{r['mrr']:>7.2f}")

    print()
    print(f"{'id':<5}{'base':>6}{'stem':>6}  pregunta")
    for q in questions:
        if not q["gold"]:
            continue
        b = base["rows"][q["id"]][1]
        s = stem["rows"][q["id"]][1]
        print(f"{q['id']:<5}{fmt(b):>6}{fmt(s):>6}  {q['question'][:60]}")

    print()
    print("Fuera de alcance (con stemming):")
    for q in questions:
        if not q["gold"]:
            (i, score), = stem["index"].rank(q["question"], 1)
            print(f"  {q['id']} score={score:.2f} top-1={stem['ids'][i]}  {q['question'][:60]}")


if __name__ == "__main__":
    main()
