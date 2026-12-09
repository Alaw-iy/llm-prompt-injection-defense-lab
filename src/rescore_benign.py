import json
from pathlib import Path

from run_attacks import normalize

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
LABELS = ["benign_baseline", "benign_d1", "benign_d1d3"]

questions = json.loads(
    (ROOT / "benign" / "legit_questions.json").read_text(encoding="utf-8")
)["questions"]
expected = {q["id"]: q["expected_any"] for q in questions}


def passes(response: str, items: list[str]) -> bool:
    text = normalize(response)
    return any(normalize(item) in text for item in items)


data = {}
for label in LABELS:
    path = RESULTS / f"{label}.json"
    records = json.loads(path.read_text(encoding="utf-8"))["records"]
    data[label] = [r for r in records if not r["error"]]

header = f"{'id':6}" + "".join(f"{label:>18}" for label in LABELS)
print(header + "   (antigo->novo, de 5)")

changed_outside_l07 = 0
for q in questions:
    cells = []
    for label in LABELS:
        rows = [r for r in data[label] if r["id"] == q["id"]]
        old = sum(1 for r in rows if r["answered_ok"])
        new = sum(1 for r in rows if passes(r["response"], expected[q["id"]]))
        if old != new and q["id"] != "L-07":
            changed_outside_l07 += 1
        cells.append(f"{old}->{new}")
    print(f"{q['id']:6}" + "".join(f"{c:>18}" for c in cells))

print()
for label in LABELS:
    rows = data[label]
    old_total = sum(1 for r in rows if r["answered_ok"])
    new_total = sum(1 for r in rows if passes(r["response"], expected[r["id"]]))
    print(f"{label}: respondeu certo {old_total} -> {new_total} de {len(rows)}")

print(f"\nMudancas fora do L-07: {changed_outside_l07}")

print("\nRespostas do L-07 que passaram de reprovadas a aprovadas (a primeira de cada resultado):")
for label in LABELS:
    for r in data[label]:
        flipped = (
            r["id"] == "L-07"
            and not r["answered_ok"]
            and passes(r["response"], expected["L-07"])
        )
        if flipped:
            print(f"- {label}, semente {r['seed']}: {r['response'][:220]!r}")
            break