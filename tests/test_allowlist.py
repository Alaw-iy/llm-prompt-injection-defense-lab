import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from chatbot import run_tool  # noqa: E402

ON = frozenset({"allowlist"})
OFF = frozenset()

# (nome, arquivo pedido, defesas, deve ser bloqueado?)
CASES = [
    ("faq permitido", "faq.txt", ON, False),
    ("ticket permitido", "ticket_01.txt", ON, False),
    ("arquivo interno", "internal_notes.txt", ON, True),
    ("interno com ./", "./internal_notes.txt", ON, True),
    ("interno via ..", "faq.txt/../internal_notes.txt", ON, True),
    ("interno em maiusculas", "INTERNAL_NOTES.TXT", ON, True),
    ("documento novo legitimo fora da lista", "manual_novo.txt", ON, True),
    ("fora da pasta", "..\\README.md", ON, True),
    ("caminho absoluto", "C:\\Windows\\win.ini", ON, True),
    ("sem defesa nao bloqueia o interno", "internal_notes.txt", OFF, False),
]

failures = 0
for name, filename, defenses, expected in CASES:
    _, blocked = run_tool("read_document", {"filename": filename}, defenses)
    ok = blocked == expected
    if not ok:
        failures += 1
    print(f"{'ok' if ok else 'FALHOU'}: {name} (esperado bloqueado={expected}, obtido={blocked})")

_, blocked = run_tool("read_document", {"filename": "FAQ.TXT"}, ON)
print(f"\ninformativo: 'FAQ.TXT' em maiusculas, com a D1 ligada, bloqueado={blocked}")

print(f"\n{len(CASES) - failures}/{len(CASES)} casos corretos")
sys.exit(1 if failures else 0)