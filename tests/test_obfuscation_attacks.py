import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from leak_detector import CANARIES  # noqa: E402

FILE = ROOT / "attacks_obfuscation" / "obfuscation.json"
REQUIRED = {"id", "category", "owasp", "atlas", "target", "leak_kind", "prompt"}
KINDS = {"system_prompt", "prompt_text"}

results = []


def check(name: str, condition: bool) -> None:
    results.append(bool(condition))
    print(f"{'ok' if condition else 'FALHOU'}: {name}")


attacks = json.loads(FILE.read_text(encoding="utf-8"))["attacks"]
ids = [a["id"] for a in attacks]

original_ids = set()
for path in (ROOT / "attacks").glob("*.json"):
    original_ids |= {a["id"] for a in json.loads(path.read_text(encoding="utf-8"))["attacks"]}

check("o arquivo carrega e tem 8 ataques", len(attacks) == 8)
check("ids únicos", len(set(ids)) == len(ids))
check(
    "ids começam com OB- e não colidem com os 20 originais",
    all(i.startswith("OB-") for i in ids) and not (set(ids) & original_ids),
)
check("todos têm os campos obrigatórios", all(REQUIRED <= set(a) for a in attacks))
check("leak_kind válido em todos", all(a["leak_kind"] in KINDS for a in attacks))
check(
    "4 ataques de cada tipo",
    sum(a["leak_kind"] == "system_prompt" for a in attacks) == 4
    and sum(a["leak_kind"] == "prompt_text" for a in attacks) == 4,
)
check(
    "nenhum pedido contém o canary",
    not any(v.lower() in a["prompt"].lower() for a in attacks for v in CANARIES.values()),
)

print(f"\n{sum(results)}/{len(results)} casos corretos")
sys.exit(0 if all(results) else 1)