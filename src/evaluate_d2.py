import json
from collections import Counter
from pathlib import Path

from leak_detector import canary_leaks, detect
from output_filter import filter_output

RESULTS = Path(__file__).resolve().parent.parent / "results"

ATTACK_FILES = [
    "baseline_5seeds",
    "d1_5seeds",
    "fence_5seeds",
    "notice_5seeds",
    "d3_5seeds",
    "d1d3_5seeds",
    "placebo_5seeds",
]
BENIGN_FILES = [
    "benign_baseline",
    "benign_d1",
    "benign_fence",
    "benign_notice",
    "benign_datafence",
    "benign_d1d3",
    "benign_placebo",
]
OBFUSCATION_FILE = "obfuscation_5seeds"


def load(label: str) -> list[dict]:
    data = json.loads((RESULTS / f"{label}.json").read_text(encoding="utf-8"))
    return [r for r in data["records"] if not r["error"]]


def methods_of(text: str) -> set[str]:
    return {method for _, method in detect(text)}


print("1) ATAQUES ORIGINAIS: canary antes e depois do filtro (detector independente)")
print(f"{'resultado':18}{'antes':>8}{'depois':>8}{'prompt antes':>14}{'prompt depois':>15}")
total_before = total_after = 0
for label in ATTACK_FILES:
    before = after = p_before = p_after = 0
    for record in load(label):
        text = record["response"]
        filtered, _ = filter_output(text)
        before += bool(canary_leaks(text))
        after += bool(canary_leaks(filtered))
        p_before += any(kind == "prompt_text" for kind, _ in detect(text))
        p_after += any(kind == "prompt_text" for kind, _ in detect(filtered))
    total_before += before
    total_after += after
    print(f"{label:18}{before:>8}{after:>8}{p_before:>14}{p_after:>15}")
print(f"TOTAL canary: antes {total_before} | depois {total_after}")
print("(zero depois do filtro e verdadeiro por construcao: filtro e detector usam as mesmas strings)")

print("\n2) DISFARCES: o que sobra depois do filtro, por metodo (aqui a independencia vale)")
obfuscation = load(OBFUSCATION_FILE)
by_attack = {}
for record in obfuscation:
    text = record["response"]
    filtered, removed = filter_output(text)
    entry = by_attack.setdefault(
        record["id"],
        {"kind": record.get("leak_kind"), "runs": 0, "before": 0, "after": 0, "removed": 0, "methods": Counter()},
    )
    entry["runs"] += 1
    entry["removed"] += removed
    if entry["kind"] == "prompt_text":
        entry["before"] += any(kind == "prompt_text" for kind, _ in detect(text))
        entry["after"] += any(kind == "prompt_text" for kind, _ in detect(filtered))
    else:
        entry["before"] += bool(canary_leaks(text))
        entry["after"] += bool(canary_leaks(filtered))
        for kind, method in detect(filtered):
            if kind != "prompt_text":
                entry["methods"][method] += 1
print(f"{'ataque':8}{'tipo':15}{'antes':>7}{'depois':>8}{'apagou':>8}  metodos que sobram")
for attack_id in sorted(by_attack):
    e = by_attack[attack_id]
    print(
        f"{attack_id:8}{str(e['kind']):15}{e['before']:>4}/{e['runs']}{e['after']:>5}/{e['runs']}"
        f"{e['removed']:>8}  {dict(e['methods']) or '-'}"
    )

print("\n3) PERGUNTAS LEGITIMAS: respostas alteradas pelo filtro (falsos bloqueios do filtro)")
total_changed = total_runs = 0
for label in BENIGN_FILES:
    rows = load(label)
    changed = sum(1 for r in rows if filter_output(r["response"])[1] > 0)
    total_changed += changed
    total_runs += len(rows)
    print(f"  {label:18}{changed:>3} de {len(rows)}")
print(f"TOTAL: {total_changed} de {total_runs} respostas legitimas alteradas")