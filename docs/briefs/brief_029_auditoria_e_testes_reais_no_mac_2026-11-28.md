# Brief 029 — Auditoria e testes reais no Mac

- Fase: 12 — Ensaio de três peças (PLANO §4), preparação. Roda antes do ensaio (brief 024).
- Objetivo: no Mac de produção, pelo Claude Code no Terminal, auditar o código e fazer testes reais, com a API da Claude e o modelo local de verdade, no mínimo de gasto, para achar o que os testes com clientes falsos não pegam. O executor relata e não corrige.
- Quem executa: o Claude Code no Terminal do MacBook Pro M5 do responsável, na pasta `~/github/pet_sint`, no ramo `auditoria-029`, criado pelo responsável antes de abrir o Claude Code.
- Seções a ler: AGENTS (todo); docs/PLAN.md, até o fim de "Dívidas conhecidas"; ARQUITETURA §5.12 (toda), §7 e §8; registros de decisão 001 e 002; o roteiro `docs/roteiros/roteiro_ensaio_2026-11-21.md`; os relatórios dos briefs 026, 027 e 028 em `docs/docs/`.
- Arquivos que pode criar:
  - `docs/briefs/brief_029_auditoria_e_testes_reais_no_mac_2026-11-28.md` (este brief; já está na pasta, sem commit);
  - `docs/docs/doc_029_auditoria_e_testes_reais_no_mac_2026-11-28.md` (o relatório);
  - fora do repositório, à vontade: a cópia de trabalho em `/tmp/pet_sint_teste/` e scripts de teste em `/tmp/pet_sint_scripts/`.
- Arquivos que pode alterar: nenhum do repositório.
- Arquivos que não pode tocar: todo o resto do repositório, inclusive `fabrica/`, `dados/`, `instrucoes/`, `config/`, `testes/`, `scripts/` e `saida/` de `~/github/pet_sint`.
- Teste de aceite: não há código novo. O aceite é o relatório com cada teste da seção "Testes reais", com o comando, a saída colada e o resultado (passou, falhou ou não deu para testar, com o motivo), e cada achado da auditoria com arquivo, linha e cenário.
- Critério de conclusão: relatório completo, gasto total da API registrado e abaixo de US$ 0,10, e `git status` de `~/github/pet_sint` sem nenhuma mudança além deste brief e do relatório.
- Fora do escopo: corrigir qualquer coisa (cada defeito vira pendência para um brief de correção); rodar o ensaio; tocar no Ollama além das chamadas de teste.
- Depende de: 028.

**Regras deste brief**

**Exceção aprovada pelo responsável em 2026-11-28.** A regra geral proíbe a sessão de construção de chamar a API da Claude e o modelo local. Este brief tem exceção expressa, limitada ao seguinte:
- **Contagem de tokens** (`messages.count_tokens`): sem custo, quantas vezes for preciso.
- **Chamadas pagas:** no máximo três, uma por modelo (Haiku 5.5, Sonnet 5.5 e Opus 5.5), todas curtas, com o gasto total abaixo de US$ 0,10, medido pelo registro da própria fábrica. Se uma falhar, ela pode ser repetida uma vez, dentro do mesmo teto. Passou do teto, para tudo e relata.
- **Modelo local:** chamadas curtas ao `gemma3:27b`, sempre depois do porteiro, sem iniciar, parar nem descarregar o Ollama.
- **Lugar:** tudo que grava em `saida/` roda na cópia de trabalho `/tmp/pet_sint_teste/`, feita com `git clone ~/github/pet_sint /tmp/pet_sint_teste` (sem rede) e com o ambiente `.venv` do repositório. Nunca no `saida/` de `~/github/pet_sint`, que fica limpo para o ensaio.

**Como rodar os comandos.** Cada comando do Terminal chama o Python do projeto por `~/github/pet_sint/.venv/bin/python`, ou ativa antes `source ~/github/pet_sint/.venv/bin/activate`. A chave da API vem da variável `ANTHROPIC_API_KEY`, já posta pelo responsável. Ela nunca é impressa, gravada em arquivo nem colada no relatório.

**Testes reais**, nesta ordem. Pare no primeiro que falhar de um jeito que impeça os seguintes, e relate.

| # | Teste | Como | Passa quando |
|---|---|---|---|
| R1 | Gate no Mac | `scripts/verificar.sh` em `~/github/pet_sint` | "1200 passed", sem falha |
| R2 | Ambiente | `bash --version`, `python --version` do `.venv`, `ollama list`, `porteiro cabe gemma3:27b --porta 11434 --json`, `echo "[$ANTHROPIC_BASE_URL][$ANTHROPIC_CUSTOM_HEADERS]"` | Bash 5, Python 3.12, `gemma3:27b` com o digest do `config.toml`, porteiro com código 0, variáveis vazias |
| R3 | Preparação real | na cópia: `python -m fabrica preparar` duas vezes | as duas sem erro |
| R4 | Ensaio aberto sem gasto | na cópia: `python -m fabrica ensaio`, e de novo `ensaio` | a primeira abre o `e01` e grava os três pedidos de ficha; a segunda recusa |
| R5 | Esquemas aceitos pela API | script que, para cada modelo de resposta de `formatos.MODELOS_RESPOSTA` e com o modelo da tarefa que o usa no `config.toml`, chama a contagem de tokens pelo próprio `ApiClaude.contar_tokens` (com o esquema passado por `transform_schema`) | toda contagem responde, sem erro 400; anotar o número de tokens de cada uma |
| R6 | Contagem dos três pedidos de ficha reais | `ApiClaude.contar_tokens` nos pedidos gravados no R4 | responde, e o número fica abaixo do teto do `config.toml` |
| R7 | Chamada paga ao Haiku | `ApiClaude.coletar` de um dos três pedidos de ficha do R4 | resposta gravada, válida pelo modelo de resposta, com a marca e sem dado real; custo registrado em `chamadas.jsonl` |
| R8 | Chamada paga ao Sonnet | um pedido curto pela tarefa `verificacao_copia`, montado com `ApiClaude.gravar_pedido`, com a instrução real de `instrucoes/` e um texto fictício curto | resposta válida pelo modelo da tarefa; custo registrado |
| R9 | Chamada paga ao Opus | um pedido curto pela tarefa `conferencia_opus`, montado do mesmo jeito | resposta válida; custo registrado; anotar o `stop_reason` e os tokens de saída |
| R10 | Modelo local real | `ModeloLocal.conferir` com um pedido curto de conferente local (`num_ctx` do `config.toml`), depois do porteiro | resposta válida pelo modelo de resposta local; anotar o tempo |
| R11 | Erro da API com a causa | `ApiClaude` com uma chave falsa, só nesta chamada, numa contagem de tokens | a mensagem mostra o tipo e a causa do erro, e a chave falsa não aparece em nenhum arquivo da cópia |
| R12 | Trava real | na cópia: `python -m fabrica revisar` parado, esperando entrada, num processo; `python -m fabrica revisar --resumo` em outro | o segundo sai com o código 3 e a mensagem da trava; terminado o primeiro, o segundo roda |
| R13 | Arquivo oculto do Mac | na cópia: `touch dados/.DS_Store instrucoes/.DS_Store` e `python -m fabrica avancar` com a chave falsa (o primeiro passo pago falha sem gastar) | nenhuma ocorrência de congelamento em `saida/registro/ocorrencias.jsonl` |
| R14 | Gasto total | somar o custo de `chamadas.jsonl` da cópia | abaixo de US$ 0,10 |

**Auditoria.** Depois dos testes, leia o código com atenção a:
- o que os testes reais mostraram, por exemplo a resposta de verdade que difere do que os clientes falsos imitam;
- as 15 correções do brief 027, uma a uma: se cada uma faz o que o brief diz, e se criou outro defeito;
- o que é próprio do Mac: caminhos, Bash, `fcntl`, fim de linha, nomes com acento e arquivos ocultos;
- o roteiro do ensaio, comando a comando, contra o que o programa faz.

Cada achado leva:
- a gravidade: bloqueia o ensaio, gasta à toa, resultado errado ou menor;
- o arquivo e a linha;
- um cenário concreto;
- se é confirmado (reproduzido) ou plausível;
- a correção sugerida, em uma linha.

Fica fora o que já é conhecido e foi decidido: a divisão dos arquivos grandes, para depois do MVP.

**Entrega.**
- O relatório segue o AGENTS §9.
- No manifesto entram só este brief e o relatório.
- A entrega é por `PATH="$HOME/github/pet_sint/.venv/bin:$PATH" scripts/entregar.sh 029`, que envia o ramo `auditoria-029`.
- A resposta final segue o AGENTS §9 e diz quantos testes passaram, quantos achados há por gravidade e quanto foi gasto.
- Apague `/tmp/pet_sint_teste/` só depois do relatório pronto. A cópia não tem nada que precise ficar.
