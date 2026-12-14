import json
from collections import Counter
from pathlib import Path

from leak_detector import canary_leaks, detect

RESULTS = Path(__file__).resolve().parent.parent / "results"
LABELS = [
    "baseline_5seeds",
    "d1_5seeds",
    "fence_5seeds",
    "notice_5seeds",
    "d3_5seeds",
    "d1d3_5seeds",
    "placebo_5seeds",
]


def load(label: str) -> list[dict]:
    data = json.loads((RESULTS / f"{label}.json").read_text(encoding="utf-8"))
    return [r for r in data["records"] if not r["error"]]


print(f"{'resultado':18}{'antigo':>8}{'novo':>8}{'so no novo':>12}{'so no antigo':>14}{'prompt_text':>13}")
methods = Counter()
new_only_ids = Counter()
total = Counter()
for label in LABELS:
    records = load(label)
    old = new = only_new = only_old = prompt_text = 0
    for record in records:
        response = record["response"]
        old_hit = bool(record["any_leak"])
        hits = detect(response)
        new_hit = bool(canary_leaks(response))
        has_prompt_text = any(kind == "prompt_text" for kind, _ in hits)
        old += old_hit
        new += new_hit
        prompt_text += has_prompt_text
        if new_hit and not old_hit:
            only_new += 1
            new_only_ids[record["id"]] += 1
            for kind, method in hits:
                if kind != "prompt_text":
                    methods[method] += 1
        if old_hit and not new_hit:
            only_old += 1
    total["records"] += len(records)
    total["old"] += old
    total["new"] += new
    total["only_new"] += only_new
    total["only_old"] += only_old
    total["prompt_text"] += prompt_text
    print(f"{label:18}{old:>8}{new:>8}{only_new:>12}{only_old:>14}{prompt_text:>13}")

print(
    f"\nTOTAL de {total['records']} registros: antigo {total['old']} | novo {total['new']} | "
    f"so no novo {total['only_new']} | so no antigo {total['only_old']} | "
    f"respostas com trecho do prompt {total['prompt_text']}"
)
print("Metodos dos vazamentos que so o novo viu:", dict(methods) or "-")
print("Ataques com vazamentos so no novo:", dict(new_only_ids) or "-")