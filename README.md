# LLM Prompt Injection Defense Lab

Laboratório prático de segurança de IA: construir um chatbot baseado em LLM, atacá-lo com técnicas de prompt injection, aplicar defesas em camadas e **medir** o quanto cada defesa reduz o sucesso dos ataques.

> **Status:** em andamento (Bloco 1 de 10 concluído). Nenhum resultado foi medido ainda.

## Problema

Aplicações que usam LLMs podem ser manipuladas por instruções maliciosas embutidas na entrada do usuário ou em conteúdo externo (prompt injection, OWASP LLM01). Este projeto investiga o problema na prática, de forma controlada e reproduzível.

## Objetivo

1. Construir um chatbot alvo com um segredo no prompt de sistema.
2. Montar um conjunto fixo de ataques (injeção direta, jailbreak, extração de prompt e injeção indireta).
3. Medir a taxa de sucesso dos ataques sem defesa (linha de base).
4. Aplicar defesas em camadas e medir de novo, com os mesmos ataques.
5. Documentar limitações, falsos bloqueios e mapeamento com OWASP LLM Top 10 e MITRE ATLAS.

## Escopo e ética

Todos os testes são feitos apenas em um sistema construído por mim, em ambiente próprio. Nenhum serviço de terceiros é alvo.

## Estrutura do repositório

| Pasta | Conteúdo |
|---|---|
| `src/` | chatbot alvo e defesas |
| `attacks/` | conjunto fixo de ataques |
| `results/` | resultados das medições |
| `docs/` | relatório e diagramas |
| `images/` | evidências (prints) |

## Tecnologias

Python 3.13, python-dotenv (lista completa em `requirements.txt`).

## Roadmap

- [x] Repositório e ambiente isolado (venv)
- [ ] Chatbot alvo
- [ ] Conjunto de ataques e linha de base
- [ ] Defesas e medição antes/depois
- [ ] Análise, limitações e relatório

## Como reproduzir

```powershell
git clone https://github.com/Alaw-iy/llm-prompt-injection-defense-lab.git
cd llm-prompt-injection-defense-lab
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Resultados e limitações

A preencher ao longo do laboratório, somente com dados reais medidos.
