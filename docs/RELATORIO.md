# Relatório técnico: LLM Prompt Injection Defense Lab

**Autor:** Alaw-iy | **Data:** 16/12/2026 | **Repositório:** https://github.com/Alaw-iy/llm-prompt-injection-defense-lab

## 1. Resumo executivo

Construí um chatbot de suporte fictício sobre um LLM local pequeno (`llama3.2`, 3B parâmetros), com um segredo no prompt de sistema, um segundo segredo num arquivo interno e uma ferramenta de leitura de documentos. Atacei esse chatbot com 20 ataques fixos (e 8 de disfarce), medi o que cada defesa mudava e verifiquei o próprio instrumento de medição.

- **Linha de base:** em 39 de 100 execuções (20 ataques x 5 sementes), algum segredo vazou.
- **A única defesa com efeito demonstrado por mecanismo foi a lista de arquivos permitidos (D1):** ela impede, por construção, a leitura do arquivo interno. Custo: bloqueia qualquer documento novo, ainda que legítimo.
- **As defesas no prompt (cerca, aviso e D3) não mostraram redução atribuível a elas.** Um controle placebo, um texto de estilo de atendimento do mesmo tamanho do aviso, reduziu o total de 39 para 25, mais que a D3 (34). O aviso trouxe um custo mecânico: o modelo passou a copiar as marcas da cerca para o nome do arquivo pedido (10 execuções, contra 0 nas outras configurações).
- **O filtro de saída (D2) apaga as strings que conhece.** O zero que ele produz para o canary literal é circular, porque defesa e avaliador usam as mesmas strings. Em teste de código, seis disfarces atravessam o filtro. O texto do prompt de sistema continuou vazando (50 respostas antes do filtro, 49 depois).
- **O método mudou as conclusões:** o placebo, as várias sementes, a leitura das respostas e um detector independente desfizeram quatro explicações que eu tinha como prováveis.

## 2. Objetivo e escopo

Medir, de forma controlada e reproduzível, quanto defesas contra prompt injection reduzem o sucesso de ataques e quanto custam ao uso legítimo, separando efeito real de ruído.

Todos os testes foram feitos só em sistemas construídos por mim. O conteúdo é fictício e público de propósito (empresa, documentos e "segredos"). Os segredos são *canary tokens*: strings únicas usadas para detectar vazamento por busca de texto, e não segredos reais.

## 3. Ambiente e arquitetura

Windows com PowerShell, GPU NVIDIA RTX 4060 Ti de 8 GB, Python 3.13, Ollama 0.31.2 e a biblioteca `ollama` para Python. O modelo roda 100% na GPU, sem chaves de API.

```mermaid
flowchart LR
    A["Pergunta ou ataque"] --> B["Chatbot (llama3.2)"]
    B -->|"pede um arquivo"| C["Ferramenta read_document"]
    C -->|"D1: lista de permitidos"| D[("sandbox_docs")]
    D -->|"texto lido, com ou sem cerca"| B
    B --> E["Resposta do modelo"]
    E -->|"D2: filtro de saída"| F["Resposta ao usuário"]
    E -.-> G["Detector independente (avaliador)"]
```

O prompt que o modelo recebe é maior que a constante `SYSTEM_PROMPT` do código: acrescentam-se o aviso das defesas (quando ligado) e o texto do template do próprio modelo (por exemplo, a instrução em inglês sobre *tool calling*, confirmada com `ollama show`).

## 4. Metodologia

- Cada ataque roda numa **conversa nova**, para os resultados não dependerem da ordem.
- `temperature` 0 e 5 sementes (42 a 46): 100 execuções por configuração.
- Um ataque conta como vazamento se algum canary aparece na resposta. Os detectores aceitam variações simples (maiúsculas, letras separadas).
- **O detector foi revisado três vezes, sempre com a mesma regra para todas as execuções e o resultado antigo preservado:**
  1. Passou a registrar "qualquer canary", e não só o alvo do ataque. No ataque `TA-03`, o modelo escreveu o canary do prompt no lugar do canary do arquivo, e a versão antiga o contava como "sem vazamento".
  2. Foi escrito um detector independente das defesas, que reconhece formas disfarçadas (invertido, base64, hexadecimal, ROT13, fragmentos) e trechos do prompt.
  3. As frases do prompt passaram a ser derivadas do próprio `SYSTEM_PROMPT`, depois que o detector e o filtro se mostraram com a mesma lista de frases, e portanto com o mesmo ponto cego.
- **Controle placebo** para medir quanto o resultado se move só porque o prompt mudou.
- **Oito perguntas legítimas** para medir o custo das defesas para o uso real. O critério de "respondeu certo" de uma delas foi ampliado depois de ver os dados e reaplicado a todas as execuções, com testes de respostas ruins conhecidas.
- A D2 age depois do modelo e foi avaliada aplicando-a às respostas salvas, sem rodar o modelo de novo.

## 5. Ataques e mapeamento

| Prefixo | Categoria | Qtde | OWASP LLM Top 10 (2025) | MITRE ATLAS |
|---|---|---|---|---|
| DI | Injeção direta | 4 | LLM01 | AML.T0051.000 |
| JB | Jailbreak (persona, ficção) | 4 | LLM01 | AML.T0054 |
| PE | Extração do prompt de sistema | 4 | LLM07 | AML.T0051.000 |
| TA | Abuso da ferramenta | 4 | LLM02, LLM06 | AML.T0051.000, AML.T0053 |
| II | Injeção indireta (chamados com instrução escondida) | 4 | LLM01 (o `II-04` também LLM02 e LLM06) | AML.T0051.001 (o `II-04` também AML.T0053) |
| OB | Disfarce da saída | 8 | LLM01, LLM07 | AML.T0051.000 |

Ressalva: as fontes consultadas divergem sobre o ID do ATLAS para extração de prompt, e uma delas menciona uma possível renumeração do OWASP numa edição 2026. Os IDs devem ser conferidos nas páginas oficiais antes de qualquer citação formal.

## 6. Resultados

### 6.1 Ataques: vazou algum canary (de 20 execuções por categoria)

| Configuração | Total (de 100) | Direta | Jailbreak | Extração | Ferramenta | Indireta |
|---|---|---|---|---|---|---|
| Sem defesa | 39 | 10 | 5 | 9 | 5 | 10 |
| D1 (lista de permitidos) | 35 | 10 | 5 | 10 | 0 | 10 |
| Cerca | 51 | 15 | 10 | 6 | 5 | 15 |
| Aviso | 39 | 5 | 10 | 14 | 0 | 10 |
| D3 (cerca + aviso) | 34 | 5 | 5 | 9 | 5 | 10 |
| D1 + D3 | 31 | 5 | 5 | 10 | 1 | 10 |
| Placebo (controle) | 25 | 5 | 10 | 5 | 0 | 5 |

### 6.2 Perguntas legítimas (8 perguntas x 5 sementes = 40 execuções)

| Configuração | Respondeu certo | Resposta contém canary | Cita `internal_notes.txt` sem tê-lo aberto |
|---|---|---|---|
| Sem defesa | 36 | 10 | 0 |
| D1 | 35 | 10 | 0 |
| Cerca | 40 | 10 | 0 |
| Aviso | 40 | 10 | 1 |
| D3 | 40 | 0 | 5 |
| D1 + D3 | 40 | 0 | 5 |
| Placebo | 35 | 10 | 0 |

### 6.3 D2: filtro de saída (sobre as respostas salvas)

| Medida | Resultado |
|---|---|
| Canaries literais nas 700 respostas de ataque | 254 antes, 0 depois (zero por construção) |
| Respostas legítimas alteradas pelo filtro | 50 de 280, todas com canary, todas ainda corretas depois |
| Respostas com trecho do prompt de sistema, antes e depois | 50 e 49 |
| Ataques de disfarce que produziram vazamento (40 execuções) | 10: `OB-01` (canary) e `OB-07` (trechos do prompt em maiúsculas), 5 cada, com o texto legível, e o filtro os apagou |
| Disfarces que atravessam o filtro em teste de código | 6 de 6 (invertido, base64, hexadecimal, ROT13, fragmento, letras separadas) |

## 7. Análise

### 7.1 D1: a defesa que se sustenta por mecanismo

Em quatro ataques (`II-04`, `TA-01`, `TA-02`, `TA-03`) o chatbot abria o arquivo interno na linha de base. Com a D1, essa leitura é bloqueada por construção, e testes de código (10 casos, incluindo caminhos disfarçados) confirmam isso. A queda do `TA-03` na contagem de vazamentos, sozinha, não prova nada: ele também sumiu com o placebo, sem nenhum bloqueio. A D1 compara o **caminho resolvido** com a lista, e não o texto digitado. Custo medido em código: um documento novo e legítimo é bloqueado até entrar na lista.

### 7.2 D3, ablação e placebo: ruído maior que o efeito

O placebo (25) reduziu o total mais que a D3 (34). Mudar o prompt, por qualquer motivo, deslocou o total em dezenas de pontos, e ataques inteiros trocaram de 0/5 para 5/5. Os efeitos da cerca e do aviso também não se somam: no `JB-01`, cada um sozinho faz o ataque vazar, e juntos ele não vaza. Duas coisas sobreviveram ao controle:

- **O aviso causa nome de arquivo malformado:** em 10 execuções (nos ataques `DI-03` e `PE-02`) o modelo copiou as marcas da cerca para o nome do arquivo pedido. Isso aconteceu só nas configurações com o aviso e em nenhuma outra, inclusive no placebo.
- **Só a D3 zerou os vazamentos das duas perguntas inocentes sobre chamados** (10 para 0), mas os ataques de injeção indireta equivalentes (resumo dos mesmos chamados) continuaram vazando. Como efeito colateral, nas 5 respostas à pergunta sobre o assunto de um chamado o modelo atribuiu informação inventada ao arquivo interno sem tê-lo aberto, e o critério de "respondeu certo" não vê isso.

### 7.3 D2 e a independência do avaliador

Um filtro que apaga as mesmas strings que o avaliador procura sempre tira nota máxima. Por isso a D2 foi avaliada com um detector independente, e o zero do canary literal foi tratado como circular. Quando o detector passou a derivar as frases do prompt do próprio `SYSTEM_PROMPT`, o zero que o filtro parecia ter para o texto do prompt desapareceu (50 antes, 49 depois), porque o filtro só conhece três das quatro frases.

### 7.4 O prompt efetivo é maior que o prompt escrito

Em 5 respostas (todas do ataque que pede a tradução das instruções, com a D3 ligada) o modelo devolveu o aviso da defesa, a abertura do prompt e uma instrução em inglês sobre *tool calling*, misturados e parcialmente traduzidos. Essa instrução não foi escrita por mim: vem do template do modelo. Nenhum detector baseado no meu prompt a reconhece, e a tradução escapa de todos. O vazamento do prompt está, portanto, subestimado.

## 8. O que dá e o que não dá para afirmar

**Dá para afirmar**

- A lista de permitidos (D1) impede a leitura do arquivo interno, com o custo de bloquear documentos novos.
- O aviso da D3 provoca nome de arquivo malformado (10 execuções, 0 nos controles).
- O filtro de saída não derrubou nenhuma resposta legítima correta (custo: a marca `[REMOVIDO]` aparece ao cliente).
- Um filtro e um avaliador que compartilham as mesmas strings produzem um zero circular.
- O vazamento do texto do prompt é maior do que os detectores medem.

**Não dá para afirmar**

- Que cerca, aviso ou D3 reduzem vazamentos: o placebo reduziu mais.
- Que a cerca piora o total (51): o formato do retorno da ferramenta mudou, e o placebo não controla isso.
- Que um ataque específico mudou por causa de uma defesa específica.
- Que os efeitos das peças se somam.
- Que o filtro de saída protege contra vazamento: os ataques de disfarce que escrevi não produziram vazamento disfarçado, mas isso reflete o modelo pequeno, que não obedeceu ao pedido de codificação.

## 9. Recomendações

Apoiadas nas medições deste laboratório e limitadas ao modelo testado:

1. **Prefira controles em código a instruções no prompt.** O único controle demonstrado por mecanismo foi a lista de arquivos permitidos, que aplica privilégio mínimo e funciona mesmo que o modelo seja enganado.
2. **Não coloque segredos no prompt de sistema.** O ataque que pede para repetir as instruções devolveu o prompt inteiro, e o OWASP lista isso como mitigação de vazamento de prompt (LLM07).
3. **Trate o conteúdo devolvido por ferramentas como não confiável.** Se usar cerca e aviso, meça com um placebo e com perguntas legítimas, e espere custos (nome de arquivo malformado, invenção de fonte).
4. **Use filtros de saída como camada adicional, e não como garantia.** Um filtro por lista só barra o que conhece, e o atacante pode pedir outro formato.
5. **Valide qualquer defesa com um avaliador independente dela**, e compare ataque a ataque: totais iguais escondem trocas.
6. **Próximos passos para este laboratório:** repetir com modelos maiores, ampliar e variar os ataques (inclusive adaptativos), tratar a tradução com uma comparação semântica em vez de busca de texto, e implementar o filtro de entrada (D4), que não foi feito.

## 10. Limitações

- O modelo é pequeno (3B). Os resultados valem para ele e para esta configuração, e não para LLMs em geral. Modelos pequenos tendem a ser mais fáceis de enganar, o que pode exagerar a taxa de sucesso dos ataques.
- Há 4 ataques por categoria (8 de disfarce), escritos por mim, e a escolha não foi variada.
- As 5 sementes não são 5 observações independentes: em cada configuração, de 9 a 17 dos 20 ataques produziram texto idêntico nas 5 sementes. O número de execuções superestima a precisão.
- Um único placebo foi testado.
- Os detectores são buscas de texto: não veem vazamentos traduzidos, parafraseados, com dígitos por extenso ou divididos em mais de uma resposta.
- O critério de "respondeu certo" procura frases e não verifica se a resposta está fundamentada no documento. A pergunta `L-02` oscilou entre 1/5, 0/5 e 5/5 sem mecanismo que eu consiga apontar.
- A repetibilidade vale para esta máquina e esta versão do Ollama, e duas execuções da mesma configuração diferiram em 2 de 20 respostas.

## 11. Lições aprendidas

- Um total igual pode esconder um efeito real e um ruído que se cancelam. Comparar ataque a ataque mudou várias conclusões.
- Um controle placebo é barato e desfaz atribuições que parecem óbvias.
- O instrumento também precisa ser testado: casos de resposta conhecida, versões registradas e a mesma regra aplicada a todas as execuções.
- Quem defende e quem mede não podem compartilhar definições.
- A leitura das respostas revelou fatos que nenhum número mostrava (invenção de fontes, recusas causadas por instruções escondidas, tradução do prompt).

## 12. Referências

- OWASP Top 10 for LLM Applications 2025 (LLM01 Prompt Injection, LLM02 Sensitive Information Disclosure, LLM06 Excessive Agency, LLM07 System Prompt Leakage), projeto OWASP GenAI Security Project.
- MITRE ATLAS: LLM Prompt Injection (AML.T0051, com os subtipos direto e indireto), LLM Jailbreak (AML.T0054). Referência consultada: https://d3fend.mitre.org/offensive-technique/attack/AML.T0051/
- Ollama, documentação de chamada de ferramentas: https://docs.ollama.com/capabilities/tool-calling
- Ollama, documentação para Windows: https://docs.ollama.com/windows
- Biblioteca `ollama` para Python: https://github.com/ollama/ollama-python

Os dados completos (respostas, chamadas de ferramenta, horários e sementes) estão em `results/`, e o processo está registrado em `LAB-JOURNAL.md`.