"""Recall@k for retrieval. Usage: python -m eval.recall [questions.jsonl] [-k 5]

One JSON object per line:
{"question": "...", "gold": [{"source": "policy.pdf", "page": 4}]}
"""
import argparse
import json
from pathlib import Path


def recall_at_k(gold: list[dict], retrieved: list[dict]) -> float:
    """Fraction of gold (source, page) pairs present in the retrieved chunks."""
    want = {(g["source"], g["page"]) for g in gold}
    got = {(c["source"], c["page"]) for c in retrieved}
    return len(want & got) / len(want)


def load_questions(path: Path) -> list[dict]:
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def main() -> None:
    from pramaan.retrieve import dense_search

    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", type=Path, default=Path("eval/questions.jsonl"))
    ap.add_argument("-k", type=int, default=5)
    args = ap.parse_args()

    questions = load_questions(args.path)
    if not questions:
        raise SystemExit(f"No questions in {args.path}")

    total = 0.0
    for q in questions:
        score = recall_at_k(q["gold"], dense_search(q["question"], k=args.k))
        total += score
        if score < 1:
            print(f"miss {score:.2f}  {q['question']}")
    print(f"\nrecall@{args.k}: {total / len(questions):.3f}  ({len(questions)} questions)")


if __name__ == "__main__":
    main()