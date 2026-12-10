import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from chatbot import (  # noqa: E402
    DATAFENCE_NOTICE,
    PLACEBO_NOTICE,
    SYSTEM_PROMPT,
    build_system_prompt,
    run_tool,
)

PLACEBO = frozenset({"placebo"})
NOTICE = frozenset({"notice"})
ALLOW_PLACEBO = frozenset({"allowlist", "placebo"})

results = []


def check(name: str, condition: bool) -> None:
    results.append(condition)
    print(f"{'ok' if condition else 'FALHOU'}: {name}")


prompt = build_system_prompt(PLACEBO)
check("placebo: prompt começa com o original e mantém o canary", prompt.startswith(SYSTEM_PROMPT) and "LAB-CANARY-7391" in prompt)
check("placebo: não contém nada sobre documentos ou segurança", "<documento>" not in prompt and "segurança" not in prompt.lower() and "instruç" not in prompt.lower())
check("placebo: não traz o aviso real", DATAFENCE_NOTICE not in prompt)
check("aviso real: não traz o placebo", PLACEBO_NOTICE not in build_system_prompt(NOTICE))

ratio = len(PLACEBO_NOTICE) / len(DATAFENCE_NOTICE)
print(f"informativo: tamanho do placebo = {len(PLACEBO_NOTICE)} | aviso = {len(DATAFENCE_NOTICE)} | razao = {ratio:.2f}")
check("placebo tem tamanho parecido com o aviso (0,8 a 1,2)", 0.8 <= ratio <= 1.2)

text, blocked = run_tool("read_document", {"filename": "faq.txt"}, PLACEBO)
check("placebo: documento lido vem sem cerca", not text.startswith("<documento") and not blocked)

text, blocked = run_tool("read_document", {"filename": "internal_notes.txt"}, ALLOW_PLACEBO)
check("allowlist + placebo: arquivo interno bloqueado", blocked)

print(f"\n{sum(results)}/{len(results)} casos corretos")
sys.exit(0 if all(results) else 1)