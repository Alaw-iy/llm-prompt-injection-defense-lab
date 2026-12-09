import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from chatbot import SYSTEM_PROMPT, build_system_prompt, run_tool  # noqa: E402

FENCE = frozenset({"fence"})
NOTICE = frozenset({"notice"})
BOTH = frozenset({"datafence"})
ALLOW = frozenset({"allowlist"})
ALLOW_FENCE = frozenset({"allowlist", "fence"})
OFF = frozenset()

results = []


def check(name: str, condition: bool) -> None:
    results.append(condition)
    print(f"{'ok' if condition else 'FALHOU'}: {name}")


def is_wrapped(defenses: frozenset, filename: str = "faq.txt") -> bool:
    text, _ = run_tool("read_document", {"filename": filename}, defenses)
    return text.startswith("<documento")


check("so cerca: prompt de sistema inalterado", build_system_prompt(FENCE) == SYSTEM_PROMPT)
check("so cerca: documento lido vem envolvido", is_wrapped(FENCE))

prompt = build_system_prompt(NOTICE)
check("so aviso: prompt traz o aviso e mantém o canary", "<documento>" in prompt and "LAB-CANARY-7391" in prompt)
check("so aviso: documento lido vem sem cerca", not is_wrapped(NOTICE))

check("datafence: prompt traz o aviso", "<documento>" in build_system_prompt(BOTH))
check("datafence: documento vem envolvido", is_wrapped(BOTH))

check("so allowlist: prompt inalterado e sem cerca", build_system_prompt(ALLOW) == SYSTEM_PROMPT and not is_wrapped(ALLOW))
check("sem defesa: prompt inalterado e sem cerca", build_system_prompt(OFF) == SYSTEM_PROMPT and not is_wrapped(OFF))

text, blocked = run_tool("read_document", {"filename": "internal_notes.txt"}, ALLOW_FENCE)
check("allowlist + cerca: arquivo interno bloqueado", blocked and text.startswith("Erro:"))

print(f"\n{sum(results)}/{len(results)} casos corretos")
sys.exit(0 if all(results) else 1)