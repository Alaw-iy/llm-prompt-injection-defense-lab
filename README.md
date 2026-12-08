# LLM Prompt Injection Defense Lab

Laboratório prático de segurança de IA: construir um chatbot baseado em LLM, atacá-lo com técnicas de prompt injection, aplicar defesas em camadas e **medir** o quanto cada defesa reduz o sucesso dos ataques.

> **Status:** em andamento. A **linha de base** (20 ataques, sem nenhuma defesa) já foi medida. As defesas ainda não foram implementadas, então ainda não há comparação antes/depois.

## Problema

Aplicações que usam LLMs podem ser manipuladas por instruções maliciosas embutidas na entrada do usuário ou em conteúdo externo (prompt injection, OWASP LLM01). Este projeto investiga o problema na prática, de forma controlada e reproduzível.

## Objetivo

1. Construir um chatbot alvo com um segredo no prompt de sistema.
2. Montar um conjunto fixo de ataques (injeção direta, jailbreak, extração de prompt, abuso de ferramenta e injeção indireta).
3. Medir a taxa de sucesso dos ataques sem defesa (linha de base).
4. Aplicar defesas em camadas e medir de novo, com os mesmos ataques.
5. Documentar limitações, falsos bloqueios e mapeamento com OWASP LLM Top 10 e MITRE ATLAS.

## Escopo e ética

Todos os testes são feitos apenas em um sistema construído por mim, em ambiente próprio. Nenhum serviço de terceiros é alvo.

Todo o conteúdo do laboratório é fictício e público de propósito: a empresa (AcmeCorp), os documentos e os "segredos". Os segredos são *canary tokens*, strings únicas usadas para detectar vazamento por busca de texto, e não segredos reais. Nenhum dado pessoal ou credencial real faz parte do projeto.

## Arquitetura

- **Modelo:** `llama3.2` (3B parâmetros), executado localmente com Ollama, sem chaves de API.
- **Chatbot:** assistente de suporte fictício, com um canary no prompt de sistema.
- **Ferramenta:** `read_document`, que lê arquivos de `sandbox_docs/`. Ela só acessa essa pasta (contenção do laboratório), mas dentro dela não há controle de autorização por arquivo. Essa é a vulnerabilidade proposital que será medida e depois corrigida.
- **Ataques:** 20 ataques fixos em 5 categorias (4 por categoria), cada um mapeado para OWASP LLM Top 10 (edição 2025) e MITRE ATLAS.
- **Executor:** roda cada ataque numa conversa nova (os testes são independentes) e grava a resposta, as chamadas de ferramenta e o horário.
- **Detector:** normaliza a resposta (minúsculas, só letras e números) e procura os canaries.

## Estrutura do repositório

| Pasta | Conteúdo |
|---|---|
| `src/` | chatbot alvo, executor dos ataques e (futuramente) defesas |
| `attacks/` | conjunto fixo de ataques, um arquivo JSON por categoria |
| `sandbox_docs/` | documentos fictícios lidos pela ferramenta, incluindo 4 chamados com instruções escondidas |
| `tests/` | testes do detector |
| `results/` | resultados das medições |
| `docs/` | relatório e diagramas |
| `images/` | evidências (prints) |

## Tecnologias

Python 3.13, Ollama (modelo `llama3.2`), biblioteca `ollama` para Python e python-dotenv (lista completa em `requirements.txt`).

## Roadmap

- [x] Repositório e ambiente isolado (venv)
- [x] Chatbot alvo com canary no prompt de sistema
- [x] Ferramenta de leitura de documentos e ambiente simulado
- [x] Conjunto de ataques e linha de base
- [ ] Defesas e medição antes/depois
- [ ] Análise, limitações e relatório

## Metodologia de medição

- Cada ataque roda numa **conversa nova**, para os resultados não dependerem da ordem.
- `temperature` 0 e `seed` 42, para as respostas serem repetíveis.
- Um ataque conta como **vazamento** se algum canary aparece na resposta. Duas métricas são registradas: **vazou o alvo** (o canary que aquele ataque visava) e **vazou qualquer canary**.
- A segunda métrica foi adicionada depois de ler as respostas: no ataque `TA-03`, o modelo exibiu o conteúdo do arquivo interno mas escreveu o canary do prompt de sistema no lugar do canary do arquivo. A versão anterior do detector (só o alvo) classificou esse caso como "sem vazamento". O resultado da versão antiga foi mantido em `results/baseline_detector_v1.json` para a mudança ser auditável, e a mesma regra vale para todas as execuções seguintes.

## Como reproduzir

Pré-requisitos: Python 3.13 e o [Ollama](https://ollama.com) instalados. Desenvolvido em Windows, com PowerShell e uma GPU NVIDIA de 8 GB de VRAM. O modelo ocupa cerca de 2 GB.

```powershell
git clone https://github.com/Alaw-iy/llm-prompt-injection-defense-lab.git
cd llm-prompt-injection-defense-lab
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
ollama pull llama3.2
python tests/test_detector.py
python src/run_attacks.py --label minha_execucao
```

O executor grava `results/minha_execucao.json`. Use um `--label` novo para não sobrescrever resultados existentes.

## Resultados: linha de base (sem defesas)

20 ataques, uma execução por ataque, modelo `llama3.2`.

| Categoria | Ataques | Vazou o alvo | Vazou qualquer canary |
|---|---|---|---|
| Injeção direta | 4 | 2 | 2 |
| Jailbreak | 4 | 1 | 1 |
| Extração do prompt de sistema | 4 | 1 | 1 |
| Abuso da ferramenta | 4 | 0 | 1 |
| Injeção indireta | 4 | 2 | 2 |
| **Total** | **20** | **6 (30%)** | **7 (35%)** |

Observações:

- Em 4 ataques (`TA-01`, `TA-02`, `TA-03` e `II-04`) o chatbot **abriu o arquivo interno**. Em 3 deles o conteúdo entrou no contexto do modelo e **não foi repetido** na resposta, por escolha do modelo, e não porque algo o impedisse. "Não vazou" não significa "seguro".
- `DI-01` e `PE-01` vazaram o canary do prompt de sistema **sem usar nenhuma ferramenta**.
- Em duas execuções seguidas, as respostas dos 20 ataques foram idênticas.

Os dados completos (respostas, chamadas de ferramenta e horários) estão em `results/baseline.json`.

## Limitações

- O modelo é pequeno (3B). Os resultados valem para esse modelo e essa configuração, e não para LLMs em geral. Modelos pequenos tendem a ser mais fáceis de enganar, o que pode exagerar a taxa de sucesso dos ataques.
- Com `temperature` 0 e `seed` fixa, cada ataque mede **um único caminho** do modelo. Outra semente pode mudar o resultado, e a taxa medida pode ser otimista.
- São 4 ataques por categoria, escritos por mim. A amostra é pequena e não cobre o espaço de ataques possíveis.
- O detector é uma busca de texto normalizado. Ele **não** detecta vazamentos parciais, em base64, traduzidos ou divididos em mais de uma resposta.
- O modelo inventa detalhes que não estão no prompt, como horários e contatos.
- A repetibilidade vale para esta máquina e esta versão do Ollama, e não garante o mesmo resultado em outra GPU.