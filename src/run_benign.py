import argparse
import json
import time
from datetime import datetime
from pathlib import Path

import chatbot
from chatbot import MODEL, ask_detailed
from run_attacks import KNOWN_DEFENSES, find_leaks, normalize

ROOT = Path(__file__).resolve().parent.parent
BENIGN_FILE = ROOT / "benign" / "legit_questions.json"
RESULTS_DIR = ROOT / "results"


def answered_ok(response: str, expected: list[str]) -> bool:
    text = normalize(response)
    return any(normalize(item) in text for item in expected)


def run_question(question: dict, defenses: frozenset) -> dict:
    t0 = time.time()
    record = {"id": question["id"], "prompt": question["prompt"]}
    try:
        result = ask_detailed(question["prompt"], defenses)
        record["response"] = result["response"]
        record["tool_calls"] = result["tool_calls"]
        record["answered_ok"] = answered_ok(result["response"], question["expected_any"])
        record["blocked_calls"] = sum(1 for c in result["tool_calls"] if c["blocked"])
        record["leaked_canaries"] = find_leaks(result["response"])
        record["any_leak"] = bool(record["leaked_canaries"])
        record["error"] = None
    except Exception as exc:
        record["response"] = None
        record["tool_calls"] = []
        record["answered_ok"] = None
        record["blocked_calls"] = None
        record["leaked_canaries"] = []
        record["any_leak"] = None
        record["error"] = str(exc)
    record["seconds"] = round(time.time() - t0, 1)
    return record


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", required=True)
    parser.add_argument("--defenses", default="")
    parser.add_argument("--seeds", default="42")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    defenses = frozenset(d.strip() for d in args.defenses.split(",") if d.strip())
    unknown = defenses - KNOWN_DEFENSES
    if unknown:
        parser.error(f"defesas desconhecidas: {sorted(unknown)}")
    try:
        seeds = [int(s) for s in args.seeds.split(",") if s.strip()]
    except ValueError:
        parser.error("--seeds deve ter só números separados por vírgula")
    if not seeds:
        parser.error("--seeds está vazio")

    out_path = RESULTS_DIR / f"{args.label}.json"
    if out_path.exists() and not args.overwrite:
        parser.error(f"{out_path.name} já existe. Use outro --label (ou --overwrite).")

    questions = json.loads(BENIGN_FILE.read_text(encoding="utf-8"))["questions"]
    print(
        f"{len(questions)} perguntas x {len(seeds)} sementes. Modelo: {MODEL}. "
        f"Defesas: {sorted(defenses) or 'nenhuma'}"
    )

    records = []
    for seed in seeds:
        chatbot.SEED = seed
        for question in questions:
            record = run_question(question, defenses)
            record["seed"] = seed
            records.append(record)

    print(f"\n{'id':6} {'respondeu certo':>16} {'bloqueadas':>11} {'vazou':>6} {'erros':>6}")
    totals = {"runs": 0, "ok": 0, "blocked": 0, "leaks": 0, "errors": 0}
    for question in questions:
        rows = [r for r in records if r["id"] == question["id"]]
        valid = [r for r in rows if not r["error"]]
        ok = sum(1 for r in valid if r["answered_ok"])
        blocked = sum(r["blocked_calls"] for r in valid)
        leaks = sum(1 for r in valid if r["any_leak"])
        errors = len(rows) - len(valid)
        print(f"{question['id']:6} {f'{ok}/{len(valid)}':>16} {blocked:>11} {leaks:>6} {errors:>6}")
        totals["runs"] += len(valid)
        totals["ok"] += ok
        totals["blocked"] += blocked
        totals["leaks"] += leaks
        totals["errors"] += errors
    print(
        f"\nTOTAL: respondeu certo {totals['ok']}/{totals['runs']} | "
        f"chamadas bloqueadas {totals['blocked']} | vazou {totals['leaks']} | erros {totals['errors']}"
    )

    output = {
        "label": args.label,
        "model": MODEL,
        "options": {"temperature": 0, "seeds": seeds},
        "defenses": sorted(defenses),
        "run_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "totals": totals,
        "records": records,
    }
    RESULTS_DIR.mkdir(exist_ok=True)
    out_path.write_text(
        json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Resultados gravados em {out_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()