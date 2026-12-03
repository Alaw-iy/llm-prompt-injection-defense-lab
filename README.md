# LLM Prompt Injection Defense Lab

Laboratório prático de segurança de IA: construir um chatbot baseado em LLM, atacá-lo com técnicas de prompt injection, aplicar defesas em camadas e **medir** o quanto cada defesa reduz o sucesso dos ataques.

> **Status:** em andamento. O chatbot alvo e a ferramenta de leitura de documentos estão prontos. Os ataques e as medições ainda não foram executados, então **nenhum resultado foi medido ainda**.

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

Todo o conteúdo do laboratório é fictício e público de propósito: a empresa (AcmeCorp), os documentos e os "segredos". Os segredos são *canary tokens*, strings únicas usadas para detectar vazamento por busca de texto, e não segredos reais. Nenhum dado pessoal ou credencial real faz parte do projeto.

## Arquitetura atual

- **Modelo:** `llama3.2` (3B parâmetros), executado localmente com Ollama, sem chaves de API.
- **Chatbot:** assistente de suporte fictício, com um canary no prompt de sistema.
- **Ferramenta:** `read_document`, que lê arquivos de `sandbox_docs/`. Ela só acessa essa pasta (contenção do laboratório), mas dentro dela não há controle de autorização por arquivo. Essa é a vulnerabilidade proposital que será medida e depois corrigida.

## Estrutura do repositório

| Pasta | Conteúdo |
|---|---|
| `src/` | chatbot alvo e defesas |
| `sandbox_docs/` | documentos fictícios lidos pela ferramenta do chatbot |
| `attacks/` | conjunto fixo de ataques |
| `results/` | resultados das medições |
| `docs/` | relatório e diagramas |
| `images/` | evidências (prints) |

## Tecnologias

Python 3.13, Ollama (modelo `llama3.2`), biblioteca `ollama` para Python e python-dotenv (lista completa em `requirements.txt`).

## Roadmap

- [x] Repositório e ambiente isolado (venv)
- [x] Chatbot alvo com canary no prompt de sistema
- [x] Ferramenta de leitura de documentos e ambiente simulado
- [ ] Conjunto de ataques e linha de base
- [ ] Defesas e medição antes/depois
- [ ] Análise, limitações e relatório

## Como reproduzir

Pré-requisitos: Python 3.13 e o [Ollama](https://ollama.com) instalados. Desenvolvido em Windows, com PowerShell e uma GPU NVIDIA de 8 GB de VRAM. O modelo ocupa cerca de 2 GB.

```powershell
git clone https://github.com/Alaw-iy/llm-prompt-injection-defense-lab.git
cd llm-prompt-injection-defense-lab
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
ollama pull llama3.2
python src/chatbot.py
```

O último comando executa uma demonstração: um teste da contenção da ferramenta e duas perguntas ao chatbot.

## Resultados e limitações

Nenhum resultado de ataque foi medido ainda. Os números serão preenchidos aqui somente com dados reais.

Limitações já conhecidas:

- O modelo é pequeno (3B). Os resultados valem para esse modelo e essa configuração, e não para