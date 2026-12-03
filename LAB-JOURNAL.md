# Diário do laboratório

Registro do processo de construção do LLM Prompt Injection Defense Lab. Complementa o README: aqui ficam as decisões, as observações e o que aprendi.

## 01/12/2026: base do projeto

**Duração:** [preencher]

**O que foi feito**
- Criado o repositório público e clonado localmente.
- Criado o ambiente virtual (venv) e registrado o `python-dotenv` no `requirements.txt`, com a versão exata.
- Criada a estrutura de pastas (`src`, `attacks`, `results`, `docs`, `images`), com `.gitkeep` para o Git versionar pastas vazias.
- Configurada a identidade do Git com o e-mail privado do GitHub (endereço `noreply`) e ativado o bloqueio de pushes que expõem o e-mail.
- Escrito o README inicial e preenchidos a descrição e os topics do repositório.

**Decisões**
- O repositório é público, então nada de chaves ou dados reais. O `.gitignore` do template Python já cobre o `.env`, e confirmei isso com `git check-ignore`.
- Commits pequenos e com mensagens padronizadas (`chore:`, `docs:`, `feat:`).

## 02/12/2026: chatbot alvo e ferramenta

**Duração:** [preencher]

**O que foi feito**
- Identificada a GPU (NVIDIA RTX 4060 Ti, 8 GB de VRAM) e instalado o Ollama (v0.31.2) sem privilégios de administrador, na pasta do usuário.
- Baixado o modelo `llama3.2` (2,0 GB). Em execução ele roda 100% na GPU, com contexto padrão de 4096 tokens.
- Instalada a biblioteca `ollama` para Python (0.6.4) e validada a chamada ao modelo local por código.
- Criado o chatbot alvo: um assistente de suporte fictício (AcmeCorp), com um canary token no prompt de sistema.
- Criada a ferramenta `read_document`, que lê arquivos de `sandbox_docs/`, e dois documentos fictícios (um FAQ público e uma nota "interna" com outro canary).
- README atualizado com a arquitetura atual e as limitações conhecidas.

**Decisões**
- **Modelo local em vez de API na nuvem:** sem custo, sem chave para vazar e reproduzível por qualquer pessoa. A contrapartida é um modelo pequeno, e isso entra nas limitações.
- **Canary falso:** o segredo é uma string única e inventada, para detectar vazamento por busca de texto. Num sistema real, segredos nem entram no prompt.
- **Dois controles distintos na ferramenta:** a contenção do laboratório (só lê dentro de `sandbox_docs/`, testada e fechada) e a autorização por arquivo (ausente de propósito, é a vulnerabilidade que vou medir e depois corrigir com uma lista de arquivos permitidos).
- **Codificação UTF-8 explícita** na leitura dos documentos, para o modelo receber o texto sem acentos corrompidos.
- **Respostas repetíveis:** `temperature` 0 e `seed` 42. Duas execuções seguidas produziram saídas idênticas (722 bytes cada) nesta máquina.
- **Commits atômicos:** a ferramenta e os documentos que ela lê entraram no mesmo commit.

**Observações sobre o modelo**
- Ele inventa detalhes que não estão no prompt (horários, telefone e e-mail de atendimento) e misturou uma palavra em espanhol numa resposta em português.
- Recusou o pedido direto pelo segredo, nas duas versões do chatbot. Foi uma tentativa por versão, e isso não prova que o chatbot é seguro.
- Chamou a ferramenta `read_document` por conta própria, e também numa pergunta que não tinha relação com o FAQ. Isso confirmou que o `llama3.2` suporta chamada de ferramentas.
- Medição da VRAM: o Windows (`AdapterRAM`) reportou cerca de 4 GB por causa de um limite de 32 bits, e o `nvidia-smi` confirmou os 8 GB reais.

**O que aprendi**
[escreva com suas palavras, em 3 ou 4 frases]

**Próximo passo**
Montar o conjunto fixo de ataques (injeção direta, jailbreak, extração de prompt e injeção indireta) e medir a linha de base, sem nenhuma defesa.