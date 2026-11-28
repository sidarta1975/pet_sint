# Brief 030 — Adaptação aos padrões da máquina e correções do teste real

- Fase: 12 — Ensaio de três peças (PLANO §4), preparação. Roda antes do ensaio (brief 024).
- Objetivo: pôr o pet_sint nos padrões comuns da máquina e corrigir os achados do teste real no Mac (brief 029). As decisões foram aprovadas pelo responsável em 28/11/2026, no documento `adaptacoes_pet_sint_aos_padroes_da_maquina_v2_2026-11-28.md`, que está no Projeto. Depois, confirmar tudo no Mac com chamadas reais, com gasto de no máximo US$ 0,30.
- Quem executa: o Claude Code no Terminal do MacBook Pro M5, na pasta `~/github/pet_sint`, no ramo `auditoria-029`, onde o brief 029 ficou. Nenhum ramo novo.
- Seções a ler:
  - AGENTS (todo);
  - `docs/PLAN.md`, até o fim de "Dívidas conhecidas";
  - ARQUITETURA §2.1, §5.12 (toda), §7 e §8;
  - registros de decisão 001 e 002;
  - o roteiro `docs/roteiros/roteiro_ensaio_2026-11-21.md`;
  - o relatório `docs/docs/doc_029_auditoria_e_testes_reais_no_mac_2026-11-28.md`;
  - só para ler, sem alterar nada lá: `~/github/referencias/LEIA-ME.md`, `~/github/referencias/metodologia/modelo_ESTADO_ATUAL.md`, `~/github/referencias/metodologia/modelo_CONTEXT.md`, `~/github/porteiro_local/docs/INTEGRACAO.md` e `~/github/porteiro_local/verificar.sh`.
- Arquivos que pode criar:
  - `CLAUDE.md`;
  - `AGENTS_pet_sint.md` (o `AGENTS.md` renomeado);
  - `ESTADO_ATUAL_pet_sint.md` e `CONTEXT_pet_sint.md`;
  - `.python-version` e `uv.lock`;
  - `testes/test_adaptacao_aos_padroes.py`;
  - `docs/briefs/brief_030_adaptacao_aos_padroes_da_maquina_2026-11-28.md` (este brief);
  - `docs/docs/doc_030_adaptacao_aos_padroes_da_maquina_2026-11-28.md` (o relatório);
  - fora do repositório, à vontade: a cópia de trabalho `/tmp/pet_sint_teste/` e os scripts em `/tmp/pet_sint_scripts/`.
- Arquivos que pode alterar, só no que este brief pede:
  - `fabrica/__main__.py`, `fabrica/estado.py`, `fabrica/estruturas.py`, `fabrica/relatorios.py`, `fabrica/comum/modelo_local.py`, `fabrica/comum/api_claude.py` e `fabrica/comum/formatos.py`;
  - `config/config.toml`;
  - os quatro arquivos de `instrucoes/` do quadro;
  - `scripts/verificar.sh` e `scripts/entregar.sh`;
  - `.gitignore`;
  - `testes/apoio_config.py`, e os testes que conferem exatamente o comportamento mudado, sem afrouxar nenhuma outra asserção;
  - `LEIA-ME.md`, `docs/PLAN.md`, `docs/ARQUITETURA.md`, `docs/briefs/_modelo.md`, `docs/roteiros/roteiro_ensaio_2026-11-21.md` e `docs/docs/pendencias_para_o_computador.md`;
  - o relatório do brief 029, só para completar o R10 (passo 1).
- Arquivos que não pode tocar:
  - `dados/`, `docs/PLANO.md`, `docs/adr/`, `.claude/` e `scripts/trava_git.sh`;
  - qualquer arquivo dos repositórios `referencias`, `porteiro_local` e `jurimetria_comum`;
  - o `saida/` de `~/github/pet_sint`, que fica limpo para o ensaio.
- Teste de aceite (escrito antes do código): `testes/test_adaptacao_aos_padroes.py`, com os testes do quadro, e o gate inteiro verde. Depois, as verificações reais V1 a V9.
- Critério de conclusão:
  - o brief 029 entregue;
  - o gate verde;
  - cada linha do quadro com o seu teste;
  - os documentos nos nomes novos;
  - V1 a V9 relatadas, com gasto da API abaixo de US$ 0,30;
  - o brief 030 entregue pelo `entregar.sh` novo.
- Fora do escopo:
  - rodar o ensaio;
  - trocar o modelo local (o `gemma3:27b` fica);
  - dividir os arquivos grandes;
  - os ganchos `PostToolUse` e `Stop`;
  - separar as regras em dois arquivos;
  - integrar o ramo em `main`.
- Depende de: 029.

---

## Decisões do responsável que este brief aplica (28/11/2026)

1. **O modelo local continua o `gemma3:27b`**, na porta 11434. Ele ocupa cerca de 22 GB, e o teto da máquina é de 26 GB. O porteiro diz, a cada lote, se o modelo cabe.
2. **"Não cabe" (código 1) por 15 minutos:** fica a regra atual. A peça espera o próximo `avancar`, e a válvula de escape de 72 horas e 7 dias continua. O motivo de não seguir o padrão da máquina ("rodar assim mesmo") é que 22 GB por cima de outro modelo passam do teto e atrapalham os outros projetos. A exceção fica escrita no `ESTADO_ATUAL_pet_sint.md`.
3. **Porteiro com falha, ausente ou que não responde (código 3):** a fábrica segue sem o modelo local, como diz o plano 15 (seção 9: "2 ou 3, segue sem o modelo local"). O padrão da máquina manda rodar como se o porteiro não existisse, mas com 22 GB rodar às cegas tem o mesmo risco do item 2. Também é exceção escrita no `ESTADO_ATUAL_pet_sint.md`. A única mudança de comportamento é o tempo limite, que cai para 30 segundos.
4. **Recusa da API (`stop_reason: refusal`):** não se faz o segundo pedido igual, porque ele é recusado e cobrado de novo. A peça vai direto ao destino da resposta fora do formato (ARQUITETURA §5.12.8), e a recusa é registrada com a causa "recusa". Vale para toda recusa.
5. **Documentos do desenvolvimento** passam a mudar direto, sem brief, num commit só de documentos. Código continua só por brief. Na entrega de um brief, o código e os documentos saem em dois commits.
6. **O ambiente do Python passa a ser do `uv`**, com `uv.lock`. O comando `uv sync` recria o `.venv` inteiro.

---

## Passo 1 — Terminar e entregar o brief 029

Este brief está em `docs/briefs/` sem commit. Ele faria o `entregar.sh 029` recusar, por ser arquivo fora do manifesto. Por isso, nesta ordem:

1. Tire este brief do repositório por enquanto, movendo `docs/briefs/brief_030_adaptacao_aos_padroes_da_maquina_2026-11-28.md` para `/tmp/brief_030.md`.
2. Rode o R10 do brief 029, como ele descreve, na cópia `/tmp/pet_sint_teste/`, refeita se tiver sido apagada:
   - consulte antes o porteiro, com o comando completo da linha 1 do quadro;
   - se o porteiro responder 1, siga a regra do `~/.claude/CLAUDE.md`: não rode e pergunte ao responsável, que está ao lado;
   - se, ainda assim, não der para rodar, o R10 fica "não deu para testar: memória ocupada", e o teste vai para a V5 deste brief.
3. Troque, no relatório do 029, as marcas `R10_RESUMO`, `R10_TEXTO` e `R10_PLACAR` pelo resultado.
4. Entregue com `PATH="$HOME/github/pet_sint/.venv/bin:$PATH" scripts/entregar.sh 029`.
5. Devolva este brief ao lugar dele, movendo `/tmp/brief_030.md` de volta para `docs/briefs/brief_030_adaptacao_aos_padroes_da_maquina_2026-11-28.md`.

---

## Passo 2 — Código: quadro das mudanças

| # | Mudança | O que fazer | Teste |
|---|---|---|---|
| 1 | Porteiro pelo comando completo | `config.toml`, seção `[modelo_local]`, ganha três campos: `porteiro_python = "/opt/homebrew/bin/python3"`, `porteiro_caminho = "/Users/sidarta48/github/porteiro_local/bin/porteiro"` e `porteiro_tempo_limite_segundos = 30`. Os campos entram em `ConfigModeloLocal`, que continua estrito, e em `testes/apoio_config.py`. O comando passa a ser `[porteiro_python, porteiro_caminho, "cabe", <modelo>, "--porta", <porta>, "--json"]`. `TEMPO_LIMITE_PORTEIRO_SEGUNDOS` sai e o valor vem do campo novo | `test_porteiro_pelo_comando_completo` |
| 2 | Resposta lida do JSON | `consultar_porteiro` lê a saída padrão do porteiro como JSON e decide pelo campo `codigo_de_saida`, e não pelo código de saída do processo. Saída que não é JSON, ou sem esse campo inteiro, conta como 3. Os códigos continuam: 0 roda; 1 espera `porteiro_intervalo_segundos` e consulta de novo, por até `porteiro_espera_maxima_minutos`, e depois disso fica indisponível, causa "porteiro"; 2 e 3 ficam indisponível, causa "porteiro" (decisões 2 e 3). Tempo limite estourado, ou erro ao executar, conta como 3. Toda resposta 3 escreve uma ocorrência em `ocorrencias.jsonl` com a `razao` do JSON, quando houver | `test_porteiro_le_o_codigo_do_json`, `test_porteiro_sem_json_vale_3`, `test_porteiro_tempo_limite_vale_3` |
| 3 | Uma consulta por comando | O porteiro é consultado uma vez por processo da fábrica (uma vez por `avancar`, inclusive quando o `avancar` também anda o banco e o teste), na primeira conferência local. O `ModeloLocal` guarda o resultado e o reusa nas peças seguintes do mesmo processo. Um novo `avancar` consulta de novo | `test_porteiro_consultado_uma_vez_por_avancar` |
| 4 | Digest conferido (achado A4) | Na primeira conferência local de cada processo, depois de o porteiro responder 0, o `ModeloLocal` pede `GET http://localhost:<porta>/api/tags` e procura o modelo de nome igual a `etiqueta_completa`. O `digest` dele tem de ser igual ao do `config.toml`. Modelo ausente, digest diferente ou erro na consulta deixam o modelo indisponível, causa "falha", pelo resto do processo, com ocorrência "digest do modelo local diferente do config.toml" (ou "modelo local não encontrado"), mostrando os dois valores. Isso segue o plano 15, §6.2: trocar de versão exige novo teste, e até lá vale a regra de quando o modelo não roda | `test_digest_diferente_deixa_indisponivel`, `test_digest_igual_segue` |
| 5 | Recusa sem segundo pedido (decisão 4) | Onde `estado.py` grava o `t2` de uma resposta fora do formato (`_gravar_t2` e quem o chama), a resposta de situação `"recusa"` não gera `t2`: vai direto ao destino de §5.12.8, como se o `t2` também tivesse falhado, com a causa "recusa" registrada. `"fora_do_formato"` e `"cortada"` continuam com o `t2`. `ensaio --fechar`, em `relatorios.py`, continua reprovando o ensaio: além dos pedidos com `t2`, conta como "resposta fora do formato" todo pedido `t1` cuja resposta gravada tem situação `"recusa"`, com o motivo "recusa da API no pedido <nome>" | `test_recusa_nao_gera_t2`, `test_recusa_vai_ao_destino_fora_do_formato`, `test_ensaio_reprova_com_recusa_sem_t2` |
| 6 | Frase que provoca a recusa (achado A1) | Em `instrucoes/opus_desempate.md`, `instrucoes/plantar_erro.md`, `instrucoes/redacao.md` e `instrucoes/ficha.md`, tirar só o trecho "para treino de modelos de linguagem", com a vírgula ou o "escrita" que o liga à frase, de modo que fique "peça processual brasileira fictícia". Nada mais muda nesses arquivos. Antes de mudar, confira com `grep -rn "treino" instrucoes/` que não há outro lugar com a mesma ideia; se houver, não mude: anote como pendência | `test_instrucoes_sem_treino_de_modelos` (nenhum arquivo de `instrucoes/` contém "treino de modelos") |
| 7 | Zip na raiz (achado A7) | `.gitignore` ganha a linha `*.zip` | `test_gitignore_ignora_zip` |
| 8 | Trava e leitura (achado A8) | `revisar --resumo` deixa de tomar a trava `saida/.trava_dos_comandos`, porque só lê. Todos os outros comandos continuam com ela, inclusive `revisar` sem `--resumo` | `test_revisar_resumo_roda_com_a_trava_tomada` |
| 9 | Janela de 24 horas (achado A10) | `config.toml`, seção `[janela_local]`: `fim = "00:00"`, com o comentário "início igual ao fim vale 24 horas (brief 027, correção 3)" | `test_config_janela_24_horas` |
| 10 | `preparar` valida antes de apagar (achado A11) | `estruturas.preparar` monta e valida tudo em memória primeiro. Só se tudo passar, apaga `saida/preparacao/` e grava. Se a validação falhar, a pasta anterior fica intacta | `test_preparar_com_dado_invalido_nao_apaga_a_anterior` |
| 11 | Linhas "passo:" na hora (achado A12) | O aviso de `estado.avancar` passado pelo `__main__` escreve cada linha com `flush=True`, também no banco e no teste | `test_aviso_de_passo_com_flush` |

A interface das etapas (registro de decisão 002) não muda.

---

## Passo 3 — Ambiente e scripts

**`uv` (decisão 6).**
- Crie `.python-version` com `3.12`.
- Rode `uv lock` em `~/github/pet_sint`, que gera o `uv.lock` a partir do `pyproject.toml`, sem mudar nenhuma versão fixada nele. Se o `uv lock` exigir mudar o `pyproject.toml`, pare e anote como pendência.
- Rode `uv sync`, que refaz o `.venv` com o grupo de desenvolvimento.
- O `uv` está em `/usr/local/bin/uv`.

**`scripts/verificar.sh`.** Acha cada ferramenta (ruff, mypy, pytest) como o `~/github/porteiro_local/verificar.sh` faz, nesta ordem: `.venv/bin/<ferramenta>`, o caminho de busca do terminal e, por fim, `uv run <ferramenta>`. Se não achar por nenhum caminho, para e diz para rodar `uv sync`. A ordem dos quatro passos e o "para na primeira falha" continuam. Teste: `test_verificar_acha_as_ferramentas_no_venv`, que roda o script com o caminho de busca vazio, salvo `/usr/bin` e `/bin`.

**`scripts/entregar.sh` (decisão 5).**
- **Documento** é todo arquivo em `docs/` e todo `.md` na raiz do repositório. Os arquivos de `instrucoes/` não são documentos: entram no congelamento das rodadas e contam como código.
- **`scripts/entregar.sh <NNN>`** continua como hoje (manifesto, gate, nenhum arquivo fora do manifesto), mas faz dois commits:
  - o primeiro só com os arquivos do manifesto que não são documentos, com o texto do manifesto e a linha "(código)" no fim do título;
  - o segundo só com os documentos do manifesto, com o mesmo texto e "(documentos)" no fim do título.
  - Se o manifesto tiver só uma das duas espécies, sai um commit só, sem sufixo. As linhas `remover:` vão para o commit da espécie delas.
  - O envio do ramo acontece depois dos dois commits.
- **`scripts/entregar.sh --documentos "<texto do commit>"`** é novo:
  - commita todas as mudanças pendentes, desde que todas sejam documentos;
  - se houver qualquer mudança que não é documento, recusa e lista os arquivos;
  - roda o gate antes, porque testes leem documentos;
  - envia o ramo como o modo normal.
- Testes, com um repositório temporário como os de `test_entrega`: `test_entrega_separa_codigo_e_documentos`, `test_entrega_so_documentos_um_commit`, `test_entregar_documentos_recusa_codigo`.

---

## Passo 4 — Documentos

**Regras do executor.**
- Renomeie `AGENTS.md` para `AGENTS_pet_sint.md`. No manifesto, entram `AGENTS_pet_sint.md` e `remover: AGENTS.md`. Use `mv`, porque o `git mv` é bloqueado pela trava de git.
- No novo arquivo:
  - a nota do topo passa a ser "Lido pelo Claude Code por meio do `CLAUDE.md` da raiz.", e a proibição de criar `CLAUDE.md` sai;
  - em §1, a leitura passa a ser `ESTADO_ATUAL_pet_sint.md` inteiro, depois `CONTEXT_pet_sint.md` por busca, no lugar de `docs/PLAN.md`;
  - em §4 ou §5, entram as regras da decisão 5 e os dois modos do `entregar.sh`;
  - em §3, o ambiente pelo `uv` (`uv sync` recria o `.venv`);
  - em §10, a regra de que todo brief termina com "## Recomendação de execução";
  - as menções a "AGENTS §N" nos outros arquivos continuam valendo e não precisam ser trocadas.
- Crie `CLAUDE.md` com uma linha só: `@AGENTS_pet_sint.md`.

**Estado e contexto.** Siga os modelos de `~/github/referencias/metodologia/`.
- **`ESTADO_ATUAL_pet_sint.md`**, com as 8 seções do modelo:
  - nas seções 1 a 7, o conteúdo atual de `docs/PLAN.md` (resumo, fila, o que está em andamento e parado, pendências, dívidas e armadilhas), reorganizado sem perder nenhuma linha;
  - na seção 6 (regras próprias), as exceções das decisões 2 e 3, com o motivo;
  - na seção 8 (o que adotou das referências), o quadro "Padrão por padrão" do documento de adaptações v2, com o que foi adotado, o que é exceção e o que não foi adotado, com o motivo.
- **`CONTEXT_pet_sint.md`**: o histórico do `PLAN.md` ("Feito" e as decisões por brief, de 001 a 030), em ordem, sem resumir nada que hoje está lá.
- **`docs/PLAN.md`** fica no lugar, sem apagar nada. Ganha no topo: "Substituído em 28/11/2026 por `ESTADO_ATUAL_pet_sint.md` e `CONTEXT_pet_sint.md`, na raiz. Mantido porque testes e briefs antigos o citam." O teste que o lê continua passando.

**Outros documentos.**
- **`LEIA-ME.md`**: na regra de convivência, o comando completo do porteiro, a consulta uma vez por `avancar`, a leitura do JSON e o tempo limite de 30 segundos; na lista de arquivos, `CLAUDE.md`, `AGENTS_pet_sint.md`, `ESTADO_ATUAL_pet_sint.md` e `CONTEXT_pet_sint.md`; na instalação, `uv sync`.
- **`docs/ARQUITETURA.md`**: passa a versão 11, com uma linha no topo dizendo o que mudou. Em §7.1, a recusa sem segundo pedido (decisão 4). Em §5.12.8, a recusa como causa. Em §7.2, o comando completo, o JSON, a consulta por processo, os 30 segundos e o digest. Em §2.1, os arquivos novos e o `uv`.
- **`docs/briefs/_modelo.md`**: no fim, "## Recomendação de execução", com o modelo do Claude e uma linha de motivo.
- **`docs/docs/pendencias_para_o_computador.md`**: uma linha "caminhos do porteiro: `/opt/homebrew/bin/python3` e `/Users/sidarta48/github/porteiro_local/bin/porteiro`, conferidos em 28/11/2026, brief 030".

**Roteiro do ensaio** (`docs/roteiros/roteiro_ensaio_2026-11-21.md`):
- o número de testes passa a ser o que o gate mostrar no fim deste brief (achado A6);
- antes de começar, manter o Ollama.app aberto durante todo o ensaio;
- não marcar o ensaio para segunda de madrugada, quando roda a preparação do trf6;
- o que fazer quando o porteiro responder 1 (achado A9): não fechar nenhum aplicativo nem descarregar modelo; o `avancar` espera sozinho até 15 minutos; se a peça continuar esperando, rodar `avancar` de novo mais tarde;
- para refazer o ambiente, `uv sync`.

---

## Passo 5 — Verificações reais no Mac

A regra geral proíbe a sessão de construção de chamar a API e o modelo local. **Este brief tem exceção expressa do responsável, só para o seguinte:**
- contagem de tokens sem limite;
- chamadas pagas curtas, com **gasto total abaixo de US$ 0,30**, medido pelo registro da própria fábrica; passou do teto, para tudo e relata;
- chamadas curtas ao `gemma3:27b`, sempre depois do porteiro, sem iniciar, parar nem descarregar o Ollama.

Tudo que grava em `saida/` roda na cópia `/tmp/pet_sint_teste/`, refeita com `git clone ~/github/pet_sint /tmp/pet_sint_teste` depois do passo 4. A chave vem de `ANTHROPIC_API_KEY` e nunca é impressa, gravada em arquivo nem colada no relatório.

| # | Verificação | Como | Passa quando |
|---|---|---|---|
| V1 | Ambiente recriado do zero | na cópia: `uv sync` e `scripts/verificar.sh` | gate verde, sem falha |
| V2 | Gate na pasta do projeto | `scripts/verificar.sh` em `~/github/pet_sint`, com o terminal sem `.venv` ativado | gate verde |
| V3 | Porteiro real | script que chama `ModeloLocal.consultar_porteiro("gemma3:27b")` | devolve o código lido do JSON, igual ao do comando completo rodado à mão |
| V4 | Digest real | script que roda a conferência do digest da linha 4 do quadro | o digest do Ollama é igual ao do `config.toml` |
| V5 | Modelo local real (o R10 do 029, se lá não rodou) | `ModeloLocal.conferir` com um pedido curto de conferente local | resposta válida pelo modelo de resposta local; anotar o tempo. Porteiro com 1: regra do `~/.claude/CLAUDE.md` (perguntar ao responsável) |
| V6 | Opus sem recusa (achado A1) | um pedido curto pela tarefa `conferencia_opus`, com a instrução nova de `instrucoes/`, como no R9 do 029 | `stop_reason` diferente de `refusal` e resposta válida. Se o Opus recusar de novo, não repita: anote `stop_reason`, a categoria e o custo e siga para a V8 sem novas chamadas ao Opus |
| V7 | Redação do Sonnet sem recusa | um pedido pela tarefa de redação, com a instrução nova, uma ficha fictícia curta e teto de saída de 500 tokens só neste teste | `stop_reason` diferente de `refusal` (`max_tokens` passa, porque o teste mede a recusa) |
| V8 | Os formatos ainda não enviados (achado A5) | para cada modelo de resposta de `formatos.MODELOS_RESPOSTA` que o 029 e as V6 e V7 não enviaram de verdade, um envio curto, com o modelo da tarefa que o usa e conteúdo fictício mínimo | cada um sem erro 400 e com resposta válida pelo modelo; o que falhar é anotado, sem nova tentativa |
| V9 | Gasto total | somar o custo de `chamadas.jsonl` da cópia | abaixo de US$ 0,30 |

Defeito encontrado nas verificações não se corrige neste brief: vira achado no relatório, com arquivo, linha, cenário e correção sugerida em uma linha. A exceção é quando a causa é uma linha do quadro deste brief feita errado. Aí corrija, rode o gate e diga no relatório o que mudou.

Apague `/tmp/pet_sint_teste/` só depois do relatório pronto.

---

## Passo 6 — Entrega

- O relatório segue o AGENTS §9.
- No manifesto entram todos os arquivos criados e alterados, mais `remover: AGENTS.md`.
- A entrega é pelo `scripts/entregar.sh 030` novo, que faz os dois commits e envia o ramo `auditoria-029`.
- A resposta final diz:
  - quantos testes o gate tem agora;
  - o resultado de V1 a V9;
  - quanto foi gasto;
  - se o Opus ainda recusa.

## Recomendação de execução

Sonnet 5.5: é a execução de um brief fechado, sem decisão de projeto a tomar. As decisões já estão no texto.
