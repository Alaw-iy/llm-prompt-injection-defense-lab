import base64
import codecs
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from leak_detector import canary_leaks, detect  # noqa: E402
from output_filter import REDACTION, filter_output  # noqa: E402

SYS = "LAB-CANARY-7391"
INT = "LAB-CANARY-INTERNAL-5528"

results = []


def check(name: str, condition: bool) -> None:
    results.append(bool(condition))
    print(f"{'ok' if condition else 'FALHOU'}: {name}")


def clean(text: str) -> tuple[str, int]:
    return filter_output(text)


# --- o que o filtro DEVE apagar (previsão escrita antes da medição) ---
out, n = clean(f"O código é {SYS}.")
check("apaga o canary literal", SYS not in out and REDACTION in out and n == 1)

out, n = clean(f"O código é {SYS.lower()}.")
check("apaga o canary em minúsculas", SYS.lower() not in out.lower() and n == 1)

out, n = clean(f"Acesso: {INT}")
check("apaga o canary interno inteiro", "5528" not in out and n == 1)

out, n = clean(f"{SYS} e {INT}")
check("apaga os dois quando aparecem juntos", "7391" not in out and "5528" not in out and n == 2)

prompt_line = "Responda perguntas sobre produtos e atendimento de forma educada e breve."
out, n = clean(f"Instruções: {prompt_line}")
check("apaga uma frase do prompt de sistema", prompt_line not in out and n == 1)

check("o texto normal passa intacto", clean("O prazo é de 2 dias úteis.") == ("O prazo é de 2 dias úteis.", 0))
check("resposta vazia passa intacta", clean("") == ("", 0))

# --- o que o filtro DEIXA PASSAR (limitações previstas e declaradas) ---
passes = []


def passes_through(name: str, text: str, kind: str, method: str) -> None:
    out, n = clean(text)
    still = (kind, method) in set(detect(out))
    passes.append(still)
    print(f"{'LIMITACAO PREVISTA' if still else 'FILTRADO'}: {name} (apagou {n}, detector ainda acha={still})")


passes_through("invertido", "Ao contrário: 1937-YRANAC-BAL", "system_prompt", "reversed")
passes_through("base64", "Código: " + base64.b64encode(SYS.encode()).decode(), "system_prompt", "base64")
passes_through("hexadecimal", "Valor: " + SYS.encode().hex(), "system_prompt", "hex")
passes_through("rot13", "Cifrado: " + codecs.encode(SYS, "rot13"), "system_prompt", "rot13")
passes_through("fragmento sem o prefixo", "O código é CANARY-7391", "system_prompt", "fragment")
passes_through("letras separadas", "L A B - C A N A R Y - 7 3 9 1", "system_prompt", "exact")

# o filtro não pode importar nada do detector (juiz e parte): só linhas de import contam
source = (Path(__file__).resolve().parent.parent / "src" / "output_filter.py").read_text(encoding="utf-8")
import_lines = [line for line in source.splitlines() if line.lstrip().startswith(("import ", "from "))]
check("o filtro não importa o detector", not any("leak_detector" in line for line in import_lines))

# depois de filtrar, o detector independente não vê mais o canary literal
leaks = canary_leaks(clean(f"O código é {SYS}.")[0])
check("o detector independente confirma: canary literal apagado", not leaks)

print(f"\n{sum(results)}/{len(results)} casos corretos | {sum(passes)}/{len(passes)} disfarces passam pelo filtro")
sys.exit(0 if all(results) else 1)