# Relatório do brief 030 — Adaptação aos padrões da máquina e correções do teste real

- Data: 2026-11-28
- Brief: `docs/briefs/brief_030_adaptacao_aos_padroes_da_maquina_2026-11-28.md`, gravado antes da execução.
- Executor: Claude Code (Opus 5.5) no Terminal do MacBook Pro M5, pasta `~/github/pet_sint`, ramo `auditoria-029`.
- **Estado: concluído em 2026-11-28.**

## Resultado em uma linha

Gate com **1231 testes**, verde. V1 a V9 passaram. Gasto da API: **US$ 0,064045**. **O Opus não recusa mais**: sem a frase "para treino de modelos de linguagem", a conferência (V6) e a cópia com erro (V8) responderam com `end_turn`.

## Passo 1 — O brief 029 terminado e entregue

- Este brief foi para `/tmp/brief_030.md` antes da entrega do 029 e voltou depois.
- O R10 rodou às 17:10, quando o porteiro respondeu 0. Antes disso, a memória estava ocupada (código 1) e o responsável mandou esperar. Resultado: resposta válida por `RespostaLocal`, em 19,6 s. O relatório do 029 recebeu o resultado no lugar de `R10_RESUMO`, `R10_TEXTO` e `R10_PLACAR`.
- Entrega: `scripts/entregar.sh 029`, commit `17007dc`, ramo `auditoria-029` enviado.

## Passo 2 — O quadro das mudanças

| # | Mudança | Onde | Teste |
|---|---|---|---|
| 1 | Porteiro pelo comando completo | `config/config.toml` (`porteiro_python`, `porteiro_caminho`, `porteiro_tempo_limite_segundos = 30`); `ConfigModeloLocal`; `ModeloLocal._comando_porteiro`; `_executar_processo(comando, tempo_limite)`; sai `TEMPO_LIMITE_PORTEIRO_SEGUNDOS` | `test_porteiro_pelo_comando_completo` |
| 2 | Resposta lida do JSON | `ModeloLocal._codigo_do_porteiro`: o `codigo_de_saida` do JSON decide. Saída que não é JSON, campo ausente ou não inteiro, código fora de 0 a 2, erro ao executar e tempo limite estourado valem 3. Toda resposta 3 grava ocorrência (`tipo` "pausa", `causa` "porteiro") com a razão | `test_porteiro_le_o_codigo_do_json`, `test_porteiro_sem_json_vale_3` (4 casos), `test_porteiro_tempo_limite_vale_3` |
| 3 | Uma consulta por comando | `ModeloLocal` guarda o resultado; `nova_consulta()` é chamada no começo de `comando_avancar`, que anda também o banco e o teste | `test_porteiro_consultado_uma_vez_por_avancar` |
| 4 | Digest conferido | `ModeloLocal._confere_o_digest`: depois de o porteiro responder 0, `GET http://localhost:<porta>/api/tags`, uma vez por comando. A comparação ignora o prefixo `sha256:`. Se falhar, o modelo fica indisponível, causa "falha", com ocorrência que mostra os dois valores | `test_digest_diferente_deixa_indisponivel` (3 casos), `test_digest_igual_segue` |
| 5 | Recusa sem segundo pedido | `estado._fora_do_formato`: com a situação "recusa", grava a ocorrência (`tipo` "parada", `causa` "recusa") e vai direto ao destino de §5.12.8. `relatorios.conferir_ensaio` reprova com "recusa da API no pedido <nome>" pela resposta `t1` gravada | `test_recusa_nao_gera_t2`, `test_recusa_vai_ao_destino_fora_do_formato`, `test_ensaio_reprova_com_recusa_sem_t2` |
| 6 | Frase que provoca a recusa | As quatro instruções; o `grep -rn "treino" instrucoes/` achou só esses quatro lugares | `test_instrucoes_sem_treino_de_modelos` |
| 7 | Zip na raiz | `.gitignore`: `*.zip` | `test_gitignore_ignora_zip` |
| 8 | Trava e leitura | `executar`: `revisar --resumo` roda sem a trava; o resto, inclusive `revisar`, continua com ela | `test_revisar_resumo_roda_com_a_trava_tomada` |
| 9 | Janela de 24 horas | `config.toml`: `fim = "00:00"`, com o comentário pedido | `test_config_janela_24_horas` |
| 10 | `preparar` valida antes de apagar | `estruturas.preparar` monta tudo em memória (`Preparacao.estruturas`). Só se passar, apaga `saida/preparacao/` e grava as estruturas e o resumo. Se falhar, nada é gravado e o comando diz que a pasta ficou como estava | `test_preparar_com_dado_invalido_nao_apaga_a_anterior` |
| 11 | Linhas "passo:" na hora | `__main__.avisar`, com `print(..., flush=True)`, passado ao `avancar`, ao banco e ao teste | `test_aviso_de_passo_com_flush` |

A interface das etapas (registro de decisão 002) não mudou. O `ModeloLocal` ganhou o parâmetro `tags` (o `/api/tags`, trocado por falso nos testes), e o `executar` agora devolve a saída padrão do porteiro em vez do código de saída.

`fabrica/comum/api_claude.py` não precisou mudar: a recusa já vinha como a situação "recusa", e o que mudou foi o destino, em `estado.py`.

## Passo 3 — Ambiente e scripts

- `.python-version` com `3.12`.
- `uv lock` gerou o `uv.lock` (32 pacotes) **sem mudar o `pyproject.toml`**. `uv sync` refez o `.venv` e atualizou duas dependências indiretas, sem versão fixa no `pyproject.toml`: `lxml` 6.1.3 → 6.2.0 e `packaging` 26.3 → 26.4.
- `scripts/verificar.sh` acha cada ferramenta no `.venv/bin`, no caminho de busca ou por `uv run`, nessa ordem. Sem nenhuma delas, para e manda rodar `uv sync`. A ordem dos quatro passos e a parada na primeira falha continuam.
- `scripts/entregar.sh`:
  - `<NNN>` faz dois commits, "(código)" e "(documentos)", ou um só, sem sufixo, quando o manifesto tem uma espécie só;
  - `--documentos "<texto>"` é novo: commita só documentos, depois do gate, e recusa listando o que não é documento.
- Testes dos scripts: `test_verificar_acha_as_ferramentas_no_venv`, `test_entrega_separa_codigo_e_documentos`, `test_entrega_so_documentos_um_commit` e `test_entregar_documentos_recusa_codigo`.

## Passo 4 — Documentos

- `AGENTS.md` renomeado para `AGENTS_pet_sint.md` com `mv`:
  - a nota do topo ficou como o brief pede, e a proibição de `CLAUDE.md` saiu;
  - §1 passa a ler `ESTADO_ATUAL` e `CONTEXT`;
  - §3 traz o `uv`;
  - §5 traz a decisão 5 e os dois modos do `entregar.sh`;
  - §10 traz a seção "## Recomendação de execução".
- `CLAUDE.md` tem uma linha só: `@AGENTS_pet_sint.md`.
- `ESTADO_ATUAL_pet_sint.md`:
  - as 8 seções do modelo;
  - as seções 1 a 7 trazem todas as linhas vivas do `docs/PLAN.md` (resumo, Doing, Backlog, decisões em aberto, pendências, dívidas e armadilhas, estas literais);
  - a seção 6 traz as duas exceções ao padrão da máquina, com o motivo;
  - a seção 8 traz o quadro "Padrão por padrão" e as duas listas que vêm logo abaixo dele, copiados de `historico/adaptacoes_pet_sint_aos_padroes_da_maquina_v2_2026-11-28.md`, que o responsável indicou na sessão. As linhas 7 e 8 trazem o que este brief decidiu, também por indicação dele. O arquivo de `historico/` não foi alterado.
- Uma conferência por programa achou no `ESTADO_ATUAL` ou no `CONTEXT` todas as linhas não vazias do `PLAN.md`, fora títulos e notas: a última que faltava, o rodapé, foi posta no `CONTEXT`.
- `CONTEXT_pet_sint.md` traz as 26 linhas de "Done" do `PLAN.md`, literais, em ordem de brief, mais as entradas do 024, 029 e 030 e os eventos de decisão. O commit do 028 (`79863a4`), que o `PLAN.md` deixou para o brief seguinte, entrou aqui.
- `docs/PLAN.md` ganhou o aviso no topo, sem apagar nada.
- `LEIA-ME.md`: a regra de convivência com o Ollama (comando completo, uma consulta por `avancar`, o JSON, 30 segundos e o digest), a lista de arquivos e o `uv sync`.
- `docs/ARQUITETURA.md`: versão 11, com a linha no topo. Mudaram §2.1 (arquivos novos, `uv`, `.gitignore`, `verificar.sh`, `entregar.sh` e os campos do porteiro), §5.12.8, §7.1 e §7.2.
- `docs/briefs/_modelo.md` ganhou "## Recomendação de execução" no fim.
- `docs/docs/pendencias_para_o_computador.md` ganhou a linha dos caminhos do porteiro.
- `docs/roteiros/roteiro_ensaio_2026-11-21.md` ganhou:
  - "1231 passed";
  - Ollama.app aberto durante todo o ensaio;
  - nada de segunda-feira de madrugada;
  - o que fazer com o porteiro em 1;
  - `uv sync` para refazer o ambiente.

## Passo 5 — Verificações reais no Mac

**Cópia de trabalho.** O `git clone ~/github/pet_sint /tmp/pet_sint_teste` traz só o que está commitado (o `17007dc`), e as mudanças deste brief só entram no git no passo 6. Por isso a cópia foi o `git clone` mais a árvore de trabalho atual por cima, por `rsync` (sem `.git`, `.venv`, `saida/`, caches, `historico/` e `treinamento_llm_offline/`). O `diff -rq` contra a pasta do projeto saiu vazio.

| # | Verificação | Resultado |
|---|---|---|
| V1 | Ambiente recriado do zero na cópia | **Passou** |
| V2 | Gate na pasta do projeto, sem `.venv` ativado | **Passou** |
| V3 | Porteiro real | **Passou** |
| V4 | Digest real | **Passou** |
| V5 | Modelo local real | **Passou** |
| V6 | Opus sem recusa | **Passou** |
| V7 | Redação do Sonnet sem recusa | **Passou** |
| V8 | Os formatos ainda não enviados | **Passou** (5 de 5) |
| V9 | Gasto total | **Passou**: US$ 0,064045 |

**V1** (`uv sync`, depois `scripts/verificar.sh`, na cópia, com o caminho de busca sem `.venv`):

```text
 + truststore==0.10.5
 + typing-extensions==4.16.0
 + typing-inspection==0.4.5
== ruff check
All checks passed!
== ruff format --check
149 files already formatted
== mypy fabrica
Success: no issues found in 34 source files
== pytest testes
======================= 1231 passed in 93.45s (0:01:33) ========================
```

**V2** (`env -i HOME=$HOME PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:$HOME/.local/bin" scripts/verificar.sh`, em `~/github/pet_sint`):

```text
== mypy fabrica
Success: no issues found in 34 source files
== pytest testes
platform darwin -- Python 3.12.14, pytest-9.2.0, pluggy-1.7.0
collected 1231 items
======================= 1231 passed in 103.87s (0:01:43) =======================
```

Sem o Homebrew no caminho de busca, o `entregar.sh` roda no Bash 3.2 do macOS, e 6 testes de entrega falham (`declare -A`). É a limitação já conhecida do brief 026, não um defeito novo.

**V3** (`v3_v4.py`, às 17:53, com a memória ocupada; e de novo às 17:55, dentro da V5):

```text
V3: comando montado ['/opt/homebrew/bin/python3', '/Users/sidarta48/github/porteiro_local/bin/porteiro', 'cabe', 'gemma3:27b', '--porta', '11434', '--json']
V3: código lido pelo ModeloLocal 1 (passa_do_teto); comando completo à mão 1; iguais: True
V3 consultar_porteiro: ResultadoPorteiro(resultado='rodou', causa=None)
```

Às 17:53, com o código 1, o executor não chamou o `consultar_porteiro`, que esperaria 15 minutos; leu uma consulta só, pelo mesmo método interno. A segunda linha mostra o mesmo código pelo comando à mão. Às 17:55, com o código 0, o `consultar_porteiro` devolveu "rodou", e o `conferir` da V5 reusou essa consulta.

**V4**:

```text
V4: digest confere: True; config.toml 6be2e2ba6843b9255820e2de2cbbe75cfdef0294ac7a531572e654d6e0eefe7d
V4: Ollama: [('gemma3:27b', '6be2e2ba6843b9255820e2de2cbbe75cfdef0294ac7a531572e654d6e0eefe7d')]
V4: ocorrências: nenhuma
```

O Ollama devolve o digest sem o prefixo `sha256:`, igual ao do `config.toml`.

**V5** (`v5_local.py`, depois do porteiro em 0 às 17:55, com a memória vazia). O R10 do 029 já tinha rodado, e por isso a V5 não era obrigatória; rodou mesmo assim, porque passa pelo código novo inteiro:

```text
itens: ['coerencia', 'pecas_anteriores'] | num_ctx: 16384
V3 consultar_porteiro: ResultadoPorteiro(resultado='rodou', causa=None)
tempo total (porteiro + Ollama): 16.0 s
resultado: rodou | causa: None | situacao: ok | fração do contexto: 0.158 | duração do envio: 16.0 s
respostas: itens=[ItemRespostaLocal(item='coerencia', resposta='nao_passa', trecho='renovação da citação pelo correio'), ItemRespostaLocal(item='pecas_anteriores', resposta='nao_passa', trecho='renovação da citação pelo correio')]
done_reason: stop | tokens: entrada=620 cache=0 raciocinio=0 saida=105
```

A resposta é válida por `RespostaLocal`. O "nao_passa" é coerente: o script juntou a ficha de uma petição inicial a uma manifestação.

**V6** (`v_pagas.py v6`: `conferencia_opus` com a instrução nova, dois itens em `risco_alto`, uma ficha fictícia curta e uma peça curta):

```text
  z_v6_teste conferencia_opus claude-opus-5-5: situacao=ok stop_reason=end_turn stop_details=None tokens=entrada=6824 cache=0 raciocinio=0 saida=338 custo=US$ 0.034056
  válida por RespostaDesempate: sim
```

**V7** (`v_pagas.py v7`: `redacao_risco_medio` com a instrução nova, a estrutura montada da petição inicial, o trecho e a ficha curta, com teto de saída de 500 só neste teste):

```text
  z_v7_teste redacao_risco_medio claude-sonnet-5-5: situacao=cortada stop_reason=max_tokens stop_details=None tokens=entrada=7103 cache=0 raciocinio=0 saida=500 custo=US$ 0.019206
  começo do texto: ## Endereçamento |  | EXCELENTÍSSIMO(A) SENHOR(A) DOUTOR(A) JUIZ(A) DE DIREITO DO JUIZADO ESPECIAL CÍVEL DA COMARCA DE CIDADE FICTÍCIA |  | Processo nº SINT-2026-100001 | ...
```

**V8** (`v_pagas.py v8`: os formatos que ainda não tinham ido num envio de verdade, com o modelo da tarefa e a instrução real de cada uma; `RespostaLocal` vai pelo Ollama, na V5):

```text
  z_v8_ficha_inicial ficha claude-haiku-5-5: situacao=ok stop_reason=end_turn stop_details=None tokens=entrada=4253 cache=0 raciocinio=0 saida=352 custo=US$ 0.000601
  válida por RespostaFichaInicial: sim
  z_v8_ficha_embargos ficha claude-haiku-5-5: situacao=ok stop_reason=end_turn stop_details=None tokens=entrada=4969 cache=0 raciocinio=0 saida=917 custo=US$ 0.000955
  válida por RespostaFichaEmbargos: sim
  z_v8_extracao extracao claude-haiku-5-5: situacao=ok stop_reason=end_turn stop_details=None tokens=entrada=3237 cache=0 raciocinio=0 saida=477 custo=US$ 0.000562
  válida por Extracao: sim
  z_v8_checklist checklist claude-haiku-5-5: situacao=ok stop_reason=end_turn stop_details=None tokens=entrada=7485 cache=0 raciocinio=964 saida=1735 custo=US$ 0.001616
  válida por RespostaChecklist: sim
  z_v8_copia copia_com_erro claude-opus-5-5: situacao=ok stop_reason=end_turn stop_details=None tokens=entrada=1327 cache=0 raciocinio=0 saida=87 custo=US$ 0.007048
  válida por RespostaCopiaOpus: sim
```

Com o 029 e a V6, os oito formatos da API passaram por um envio de verdade.

**V9**:

```text
  z_v6_teste_v1_conferencia_opus_t1 claude-opus-5-5 entrada=6824 saida=338 US$ 0.034056
  z_v7_teste_v1_redacao_risco_medio_t1 claude-sonnet-5-5 entrada=7103 saida=500 US$ 0.019206
  z_v8_ficha_inicial_v1_ficha_t1 claude-haiku-5-5 entrada=4253 saida=352 US$ 0.000601
  z_v8_ficha_embargos_v1_ficha_t1 claude-haiku-5-5 entrada=4969 saida=917 US$ 0.000955
  z_v8_extracao_v1_extracao_t1 claude-haiku-5-5 entrada=3237 saida=477 US$ 0.000562
  z_v8_checklist_v1_checklist_t1 claude-haiku-5-5 entrada=7485 saida=1735 US$ 0.001616
  z_v8_copia_v1_copia_com_erro_t1 claude-opus-5-5 entrada=1327 saida=87 US$ 0.007048
  total: US$ 0.064045 (teto US$ 0.30)
```

Nenhum defeito apareceu nas verificações, e por isso nenhuma linha do quadro foi corrigida depois delas.

## RELATÓRIO FINAL

- Brief executado: 030 — Adaptação aos padrões da máquina e correções do teste real (Fase 12, preparação).

- Arquivos criados:
  - `CLAUDE.md` — `@AGENTS_pet_sint.md`;
  - `AGENTS_pet_sint.md` — o `AGENTS.md` renomeado e ajustado;
  - `ESTADO_ATUAL_pet_sint.md` e `CONTEXT_pet_sint.md`;
  - `.python-version` e `uv.lock`;
  - `testes/test_adaptacao_aos_padroes.py` — 20 testes de aceite (25 casos com os parâmetros), escritos antes do código;
  - `docs/briefs/brief_030_adaptacao_aos_padroes_da_maquina_2026-11-28.md` (o brief) e este relatório;
  - fora do repositório: a cópia `/tmp/pet_sint_teste/` (apagada no fim) e os scripts `/tmp/pet_sint_scripts/v3_v4.py`, `v5_local.py`, `v_pagas.py` e `v_pagas_ficha.py`.

- Arquivos alterados (com resumo da mudança em uma linha cada):
  - `fabrica/comum/modelo_local.py` — porteiro pelo comando completo, lido do JSON, com 3 para toda falha e a ocorrência; uma consulta por comando (`nova_consulta`); digest conferido em `/api/tags`;
  - `fabrica/comum/formatos.py` — `ConfigModeloLocal` com `porteiro_python`, `porteiro_caminho` e `porteiro_tempo_limite_segundos`;
  - `fabrica/estado.py` — recusa vai direto ao destino de §5.12.8, sem `t2`, com a ocorrência "recusa";
  - `fabrica/relatorios.py` — `ensaio --fechar` reprova pela resposta `t1` recusada;
  - `fabrica/estruturas.py` — `preparar` valida tudo em memória antes de apagar e gravar;
  - `fabrica/__main__.py` — `revisar --resumo` sem a trava; aviso com `flush`; `nova_consulta` a cada `avancar`; `preparar` com falha diz que nada foi gravado;
  - `config/config.toml` — os três campos do porteiro e `fim = "00:00"`;
  - `instrucoes/opus_desempate.md`, `plantar_erro.md`, `redacao.md` e `ficha.md` — sem "para treino de modelos de linguagem";
  - `scripts/verificar.sh` — acha as ferramentas no `.venv`, no caminho de busca ou por `uv run`;
  - `scripts/entregar.sh` — dois commits (código e documentos) e o modo `--documentos`;
  - `.gitignore` — `*.zip`;
  - `testes/apoio_config.py` — os dois caminhos do porteiro entre os valores provisórios dos testes;
  - `testes/test_modelo_local.py` — o porteiro falso devolve JSON; `tags_do_config`; o comando completo; o teste do comando com uma consulta por comando;
  - `testes/test_estado.py`, `testes/test_integracao.py` e `testes/test_conferencia_etapas.py` — o porteiro falso devolve JSON, o `/api/tags` falso, e o `avancar` do `test_estado` chama `nova_consulta`;
  - `testes/test_correcoes_antes_do_ensaio.py` — a trava é conferida com `revisar` (o `--resumo` não a toma mais); o tempo limite do porteiro vem do parâmetro;
  - `testes/test_travas.py` — com `preparar` em falha, o motivo sai na tela e o `resumo.md` não é gravado;
  - `testes/test_entrega.py` — a entrega com código e documento faz dois commits;
  - `LEIA-ME.md`, `docs/ARQUITETURA.md` (versão 11), `docs/PLAN.md` (aviso no topo), `docs/briefs/_modelo.md`, `docs/roteiros/roteiro_ensaio_2026-11-21.md` e `docs/docs/pendencias_para_o_computador.md` — como no passo 4;
  - removido: `AGENTS.md` (renomeado para `AGENTS_pet_sint.md`).

- Arquivos preservados literalmente na área afetada: `dados/`, `docs/PLANO.md`, `docs/adr/`, `.claude/`, `scripts/trava_git.sh`, `fabrica/comum/api_claude.py`, o relatório do 029 depois do commit `17007dc`, os demais arquivos de `instrucoes/`, `historico/` e os repositórios `referencias`, `porteiro_local` e `jurimetria_comum`. O `saida/` de `~/github/pet_sint` não foi tocado.

- Testes rodados e resultado (com a saída colada):
  - testes de aceite antes do código: `23 failed, 2 passed in 8.36s`. Os dois que já passavam conferem comportamento que se mantém: o destino de formato da recusa e a entrega só de documentos em um commit;
  - gate final na pasta do projeto, que é a V2, com a saída colada acima: `1231 passed`, com `ruff check`, `ruff format --check` e `mypy` verdes.

- Comandos executados:
  - entrega do 029: `mv` do brief 030, porteiro pelo comando completo, `r10_local.py` e `scripts/entregar.sh 029`;
  - testes: `pytest` nos testes novos e nos afetados, `ruff format`, `ruff check` e `scripts/verificar.sh` (três vezes);
  - ambiente e arquivos: `uv lock`, `uv sync`, `mv AGENTS.md AGENTS_pet_sint.md`;
  - cópia: `git clone` com `rsync`, depois `uv sync` e `scripts/verificar.sh`;
  - verificações: os scripts de `/tmp/pet_sint_scripts/`, `porteiro cabe` (várias vezes), `porteiro status` e `scripts/entregar.sh 030`;
  - chamadas pagas: 7, com US$ 0,064045 no total; chamadas ao `gemma3:27b`: 1 (V5), além da do R10 no 029.

- Lista de arquivos para `git add` e texto do commit:

```
fabrica/__main__.py
fabrica/comum/formatos.py
fabrica/comum/modelo_local.py
fabrica/estado.py
fabrica/estruturas.py
fabrica/relatorios.py
config/config.toml
instrucoes/ficha.md
instrucoes/opus_desempate.md
instrucoes/plantar_erro.md
instrucoes/redacao.md
scripts/entregar.sh
scripts/verificar.sh
.gitignore
.python-version
uv.lock
testes/apoio_config.py
testes/test_adaptacao_aos_padroes.py
testes/test_conferencia_etapas.py
testes/test_correcoes_antes_do_ensaio.py
testes/test_entrega.py
testes/test_estado.py
testes/test_integracao.py
testes/test_modelo_local.py
testes/test_travas.py
CLAUDE.md
AGENTS_pet_sint.md
ESTADO_ATUAL_pet_sint.md
CONTEXT_pet_sint.md
LEIA-ME.md
docs/ARQUITETURA.md
docs/PLAN.md
docs/briefs/_modelo.md
docs/briefs/brief_030_adaptacao_aos_padroes_da_maquina_2026-11-28.md
docs/docs/doc_030_adaptacao_aos_padroes_da_maquina_2026-11-28.md
docs/docs/pendencias_para_o_computador.md
docs/roteiros/roteiro_ensaio_2026-11-21.md
remover: AGENTS.md

Brief 030: adaptação aos padrões da máquina e correções do teste real

O porteiro passa a ser chamado pelo comando completo, lido pelo JSON e
consultado uma vez por avancar, com 30 segundos de tempo limite; o digest
do modelo local é conferido no Ollama. A recusa da API vai direto ao
destino da resposta fora do formato, sem segundo pedido. Sai das
instruções a frase que fazia o Opus recusar. Entram o uv, a entrega em
dois commits, as regras em AGENTS_pet_sint.md lidas pelo CLAUDE.md e o
estado em ESTADO_ATUAL e CONTEXT. Verificado no Mac com chamadas reais
(US$ 0,064): o Opus não recusa mais.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```

- Pendências e decisões que ficaram abertas:
  1. **`uv` fora do lugar do brief:** não existe `/usr/local/bin/uv`. O `uv` está em `~/.local/bin/uv` (0.13.9) e no Homebrew (`/opt/homebrew/bin/uv`, 0.11.27); foi usado o do caminho de busca. O `verificar.sh` não depende do caminho, porque usa `command -v uv`.
  2. **`localhost` no `/api/tags`:** o brief pede `http://localhost:<porta>/api/tags`; o AGENTS §3 diz que a fábrica só conecta em `127.0.0.1:11434`. Foi seguido o brief. Resolver para `127.0.0.1` é uma linha (`ENDERECO_TAGS`), se o responsável preferir.
  3. **Tempo limite do `/api/tags`:** é a constante `TEMPO_LIMITE_TAGS_SEGUNDOS = 30` no código, como os 900 s do Ollama (brief 027), e não um valor do `config.toml`. O brief não diz onde fica.
  4. **AGENTS §9 e §11:** ainda pedem "Resumo, Doing, Backlog e Done do `docs/PLAN.md` atualizados", mas o `PLAN.md` foi substituído pelo `ESTADO_ATUAL` e pelo `CONTEXT`. O brief não pediu essa troca, e ela ficou para o responsável, que agora pode fazê-la sem brief (decisão 5).
  5. **`ficha.md`:** o texto original não tinha "fictícia" depois de "peça processual brasileira" ("o caso fictício de uma peça processual brasileira, para treino…"). Tirado só o trecho, a frase ficou "o caso fictício de uma peça processual brasileira.", e o teste confere essa forma.
  6. **Ocorrências novas:** a recusa é gravada com `tipo` "parada" e `causa` "recusa"; a resposta 3 do porteiro, com `tipo` "pausa" e `causa` "porteiro"; o digest, com `tipo` "pausa" e `causa` "falha". O brief fixou só as causas.
  7. **`preparar` com falha:** o `resumo.md` não é mais gravado, porque a pasta anterior fica intacta. O motivo e as conferências saem na tela.
  8. **Bash 3.2:** o `entregar.sh` continua precisando do Bash 5 (`declare -A`), como já registrado no brief 026.
  9. **Antes do ensaio:** integrar o ramo `auditoria-029` em `main`, fora do escopo deste brief. O roteiro manda rodar o ensaio no `main` atualizado.
  10. **Mapas de outros repositórios:** o mapa de modelos e o mapa de portas do porteiro não listam o pet_sint. São de outros repositórios, que este brief proíbe tocar.

- Resumo, Doing, Backlog e Done do `docs/PLAN.md` atualizados: não. O `PLAN.md` foi substituído pelo `ESTADO_ATUAL_pet_sint.md` e pelo `CONTEXT_pet_sint.md`, que receberam o estado e o histórico até o brief 030; o `PLAN.md` ganhou só o aviso no topo, como o brief pede.

## Recomendação de execução

Sonnet 5.5: o próximo passo é o ensaio (brief 024), rodado pelo responsável; a leitura do resultado é um brief fechado.
