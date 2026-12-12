"""Evalúa la recuperación contra eval/questions.jsonl.

Métricas (solo preguntas con fragmentos esperados):
  hit@k : al menos un fragmento esperado aparece en el top k
  MRR   : promedio de 1/posición del primer fragmento esperado
Las preguntas con gold vacío están fuera de alcance: se muestra el top-1 y
su score para decidir luego un umbral de "no encontré esto".
"""
import json
import pathlib

from retrieve import BM25

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load_jsonl(path):
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def main():
    chunks = load_jsonl(ROOT / "data" / "chunks.jsonl")
    ids = [c["id"] for c in chunks]
    questions = load_jsonl(ROOT / "eval" / "questions.jsonl")

    known = set(ids)
    for q in questions:
        bad = [g for g in q["gold"] if g not in known]
        if bad:
            raise SystemExit(f"{q['id']}: fragmentos esperados inexistentes {bad}")

    index = BM25([c["text"] for c in chunks])
    K = 5
    in_scope = [q for q in questions if q["gold"]]
    hit3 = hit5 = 0
    rr_sum = 0.0

    print(f"{'id':<5}{'rank':>5}  {'top-1':<16} pregunta")
    for q in in_scope:
        ranked = [ids[i] for i, _ in index.rank(q["question"], K)]
        first = next((pos for pos, cid in enumerate(ranked, 1) if cid in q["gold"]), None)
        if first is not None and first <= 3:
            hit3 += 1
        if first is not None:
            hit5 += 1
            rr_sum += 1 / first
        rank_txt = str(first) if first else "-"
        print(f"{q['id']:<5}{rank_txt:>5}  {ranked[0]:<16} {q['question'][:70]}")

    n = len(in_scope)
    print()
    print(f"Preguntas en alcance: {n}")
    print(f"hit@3: {hit3}/{n} = {hit3 / n:.2f}")
    print(f"hit@5: {hit5}/{n} = {hit5 / n:.2f}")
    print(f"MRR  : {rr_sum / n:.2f}")

    print()
    print("Fuera de alcance (esperado: top-1 con score bajo):")
    for q in questions:
        if not q["gold"]:
            (i, s), = index.rank(q["question"], 1)
            print(f"  {q['id']} score={s:.2f} top-1={ids[i]}  {q['question'][:60]}")


if __name__ == "__main__":
    main()
