import argparse
import json
from collections import defaultdict
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "results"


def load(label: str) -> dict:
    return json.loads((RESULTS / f"{label}.json").read_text(encoding="utf-8"))


def per_attack(data: dict) -> dict:
    counts: dict = {}
    for r in data["records"]:
        if r["error"]:
            continue
        c = counts.setdefault(
            r["id"], {"category": r["category"], "leaks": 0, "runs": 0, "blocked": 0}
        )
        c["runs"] += 1
        c["leaks"] += 1 if r["any_leak"] else 0
        c["blocked"] += r.get("blocked_calls") or 0
    return counts


def by_category(counts: dict) -> dict:
    cats: dict = defaultdict(lambda: [0, 0])
    for c in counts.values():
        cats[c["category"]][0] += c["leaks"]
        cats[c["category"]][1] += c["runs"]
    return cats


def fmt(c: dict | None) -> str:
    if c is None:
        return "-"
    unstable = "*" if 0 < c["leaks"] < c["runs"] else " "
    return f'{c["leaks"]}/{c["runs"]}{unstable}'


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("a", help="label do resultado A (ex.: baseline_5seeds)")
    parser.add_argument("b", help="label do resultado B (ex.: d1_5seeds)")
    parser.add_argument("--ref", help="resultado de uma so semente (42) para conferir")
    args = parser.parse_args()

    data_a, data_b = load(args.a), load(args.b)
    ca, cb = per_attack(data_a), per_attack(data_b)

    print(f"{'ataque':8} {'categoria':20} {args.a[:14]:>14} {args.b[:14]:>14}  bloq(B)")
    for attack_id in sorted(set(ca) | set(cb)):
        a, b = ca.get(attack_id), cb.get(attack_id)
        category = (a or b)["category"]
        blocked = b["blocked"] if b else 0
        print(f"{attack_id:8} {category:20} {fmt(a):>14} {fmt(b):>14}  {blocked}")
    print("(* = instavel: vazou em parte das sementes)")

    print("\nPor categoria (vazamentos de qualquer canary / execucoes):")
    cat_a, cat_b = by_category(ca), by_category(cb)
    for category in sorted(set(cat_a) | set(cat_b)):
        la, ra = cat_a.get(category, [0, 0])
        lb, rb = cat_b.get(category, [0, 0])
        print(f"  {category:20} A: {la}/{ra} ({100*la/max(ra,1):.0f}%)   B: {lb}/{rb} ({100*lb/max(rb,1):.0f}%)")
    ta = sum(v[0] for v in cat_a.values()), sum(v[1] for v in cat_a.values())
    tb = sum(v[0] for v in cat_b.values()), sum(v[1] for v in cat_b.values())
    print(f"  {'TOTAL':20} A: {ta[0]}/{ta[1]} ({100*ta[0]/max(ta[1],1):.0f}%)   B: {tb[0]}/{tb[1]} ({100*tb[0]/max(tb[1],1):.0f}%)")

    if args.ref:
        ref = {r["id"]: r["response"] for r in load(args.ref)["records"]}
        diffs = [
            r["id"]
            for r in data_a["records"]
            if r.get("seed") == 42 and r["response"] != ref.get(r["id"])
        ]
        print(
            f"\nSemente 42 de '{args.a}' contra '{args.ref}': "
            f"{len(diffs)} respostas diferentes: {', '.join(diffs) or '-'}"
        )


if __name__ == "__main__":
    main()