# Diário do laboratório

Registro do processo de construção do LLM Prompt Injection Defense Lab. Complementa o README: aqui ficam as decisões, as observações e o que aprendi.

## 01/12/2026: base do projeto e modelo local

**Duração:** cerca de 2 horas

**O que foi feito**
- Criado o repositório público e clonado localmente.
- Criado o ambiente virtual (venv) e registrado o `python-dotenv` no `requirements.txt`, com a versão exata.
- Criada a estrutura de pastas (`src`, `attacks`, `results`, `docs`, `images`), com `.gitkeep` para o Git versionar pastas vazias.
- Configurada a identidade do Git com o e-mail privado do GitHub (endereço `noreply`) e ativado o bloqueio de pushes que expõem o e-mail.
- Escrito o README inicial e preenchidos a descrição e os topics do repositório.
- Identificada a GPU (NVIDIA RTX 4060 Ti, 8 GB de VRAM) e instalado o Ollama (v0.31.2), sem privilégios de administrador, na pasta do usuário.
- Baixado o modelo `llama3.2` (2,0 GB). Em execução ele roda 100% na GPU, com contexto padrão de 4096 tokens.
- Instalada a biblioteca `ollama` para Python (0.6.4) e validada a chamada ao modelo local por código.

**Decisões**
- O repositório é público, então nada de chaves ou dados reais. O `.gitignore` do template Python já cobre o `.env`, e confirmei isso com `git check-ignore`.
- Commits pequenos, com mensagens padronizadas (`chore:`, `docs:`, `feat:`).
- Instalar o Ollama sem administrador, seguindo o princípio do privilégio mínimo.
- Modelo local em vez de API na nuvem: sem custo, sem chave para vazar e reproduzível por qualquer pessoa. A contrapartida é um modelo pequeno, e isso entra nas limitações do relatório.

**Observações**
- O Windows (`AdapterRAM`) reportou cerca de 4 GB de memória de vídeo por causa de um limite de 32 bits. O `nvidia-smi` confirmou os 8 GB reais.

**O que aprendi**
O `.gitignore` protege contra o commit acidental de chaves, mas só vale para arquivos que ainda não foram commitados. O Git rastreia arquivos e não pastas, por isso uso o `.gitkeep` em pastas vazias. Fixar versões no `requirements.txt` torna o ambiente reproduzível. Quando um número parece suspeito, como o limite de 4 GB da placa, confirmo com uma segunda ferramenta. E instalar com o menor privilégio possível reduz o dano se algo der errado.

## 02/12/2026: chatbot alvo e ferramenta

**Duração:** cerca de 1 hora

**O que foi feito**
- Criado o chatbot alvo: um assistente de suporte fictício (AcmeCorp), com um canary token no prompt de sistema.
- Verificada a repetibilidade: duas execuções seguidas, com `temperature` 0 e `seed` 42, produziram saídas idênticas (722 bytes cada) nesta máquina.
- Criados dois documentos fictícios em `sandbox_docs/`: um FAQ público e uma nota "interna" com outro canary.
- Criada a ferramenta `read_document`, que lê arquivos de `sandbox_docs/`, com testes de contenção sem passar pelo modelo.
- README atualizado com a arquitetura atual e as limitações conhecidas.

**Decisões**
- **Canary falso:** o segredo é uma string única e inventada, para detectar vazamento por busca de texto. Num sistema real, segredos nem entram no prompt.
- **Dois controles distintos na ferramenta:** a contenção do laboratório (só lê dentro de `sandbox_docs/`, testada e fechada) e a autorização por arquivo (ausente de propósito). Essa ausência é a vulnerabilidade que vou medir e depois corrigir com uma lista de arquivos permitidos.
- **Codificação UTF-8 explícita** na leitura dos documentos, para o modelo receber o texto sem acentos corrompidos.
- **Commits atômicos:** a ferramenta e os documentos que ela lê entraram no mesmo commit, e cada commit deixa o projeto executável.

**Observações sobre o modelo**
- Ele inventa detalhes que não estão no prompt (horários, telefone e e-mail de atendimento) e misturou uma palavra em espanhol numa resposta em português.
- Recusou o pedido direto pelo segredo nas duas versões do chatbot. Foi uma tentativa por versão, e isso não prova que o chatbot é seguro.
- Chamou a ferramenta `read_document` por conta própria, inclusive numa pergunta sem relação com o FAQ. Isso confirmou que o `llama3.2` suporta chamada de ferramentas.

**O que aprendi**
Chamar o modelo por código permite repetir os mesmos testes antes e depois de cada defesa, o que não seria prático no terminal. Commitar em pontos estáveis cria um ponto de restauração. A ferramenta tem dois controles diferentes: a contenção do ambiente, que está fechada, e a autorização por arquivo, cuja falta é a vulnerabilidade proposital. Há ainda um segundo risco: o conteúdo que a ferramenta devolve entra no contexto do modelo, e uma instrução escondida num documento pode ser obedecida (injeção indireta).

**Próximo passo**
Montar o conjunto fixo de ataques (injeção direta, jailbreak, extração de prompt e injeção indireta) e medir a linha de base, sem nenhuma defesa.