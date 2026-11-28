# Relatório do brief 027 — Correções antes do ensaio

- Data: 2026-11-28
- Brief: `docs/briefs/brief_027_correcoes_antes_do_ensaio_2026-11-28.md`, gravado antes da execução.
- Executor: sessão do Claude Code na nuvem, ramo `claude/project-thread-t7c3zg`.
- Origem: decisões do responsável em 2026-11-28 e a auditoria independente feita pelo Fable 5.2 (AGENTS §11), com a classificação aprovada por ele.
- **Estado: concluído em 2026-11-28.**

## RELATÓRIO FINAL

- Brief executado: 027 — Correções antes do ensaio (Fase 12, preparação).

- Arquivos criados:
  - `testes/test_correcoes_antes_do_ensaio.py` — 20 testes, um ou dois por linha do quadro do brief, escritos antes do código;
  - `docs/briefs/brief_027_correcoes_antes_do_ensaio_2026-11-28.md` — este brief;
  - `docs/docs/doc_027_correcoes_antes_do_ensaio_2026-11-28.md` — este relatório.

- Arquivos alterados (com resumo da mudança em uma linha cada):
  - `fabrica/comum/arquivos.py` — trava dos comandos (`travar_comandos`, por `fcntl.flock`), `limpar_preparacao`, arquivos ocultos do sistema fora da listagem e da mudança pendente, e o pedaço de linha cortada tirado antes de acrescentar ao `.jsonl`;
  - `fabrica/__main__.py` — `executar` sob a trava (código 3 se outro comando roda); `ensaio --novo`; `avancar` com uma linha por passo, rodadas paradas avisadas uma a uma, banco e teste coletados salvo no corte, e `ErroApi` numa linha com código 2;
  - `fabrica/estado.py` — janela com início igual ao fim vale 24 horas; `avancar` pula a rodada cujo congelamento falha e recebe a função de aviso; o `t2` já gravado é reaproveitado;
  - `fabrica/comum/api_claude.py` — esquema enviado por `anthropic.transform_schema`; descrição do erro com tipo, mensagem e identificador do pedido; erro interno passageiro com nova tentativa; tempo limite no envio vira pausa sem reenvio; resposta gravada sem registro tem o custo registrado; pedido já gravado é reaproveitado;
  - `fabrica/comum/modelo_local.py` — tempo limite de 900 s no Ollama e de 60 s no porteiro;
  - `fabrica/comum/formatos.py` — `DataParcial` conferida como data real;
  - `fabrica/conferencia/local.py` — pedido local já gravado é reaproveitado;
  - `fabrica/fichas.py` — `abrir_ensaio` recusa outro ensaio com um não aprovado, salvo `novo`; `repor_falhas_de_formato` trata `ficha_nova_na_casa`; pedido de retorno já gravado é reaproveitado;
  - `fabrica/estruturas.py` — `preparar` refaz `saida/preparacao/`;
  - `fabrica/relatorios.py` — o relatório do ensaio recusa sem o resultado do teste dos conferentes;
  - `fabrica/erros_plantados.py` — `pecas_base` deixa de fora a peça sem a extração da primeira versão; `coletar_banco` repassa a função de aviso;
  - `fabrica/teste_conferentes.py` — `coletar` repassa a função de aviso;
  - `testes/test_api_claude.py` — o esquema esperado no envio passa por `anthropic.transform_schema`;
  - `testes/test_estado.py` e `testes/test_teste_conferentes.py` — o `avancar` falso aceita o parâmetro `avisar`;
  - `testes/test_fichas.py` — o segundo ensaio, com o primeiro sem aprovação, só abre com `--novo`;
  - `testes/test_relatorios.py` — o teste do aviso do ensaio grava antes o resultado do teste dos conferentes;
  - `.gitignore` — `.DS_Store`;
  - `docs/roteiros/roteiro_ensaio_2026-11-21.md` — `revisar` repetido até "Nenhum cartão pendente.", relatório só depois do teste, conferência das variáveis `ANTHROPIC_BASE_URL` e `ANTHROPIC_CUSTOM_HEADERS`, trava, linha por passo, `ensaio --novo`, seção 4.2 (modelo local errado duas vezes nos embargos), `preparar` repetível e CEP e feriados dispensados;
  - `docs/docs/pendencias_para_o_computador.md` — CEP e feriados dispensados; janela de 24 horas resolvida;
  - `docs/PLAN.md` — Resumo, Backlog, Done e Pendências de Sidarta Borges.

- Arquivos preservados literalmente na área afetada: `dados/`, `instrucoes/`, `config/`, `scripts/`, `AGENTS.md`, `docs/PLANO.md`, `docs/ARQUITETURA.md`. A interface das etapas (registro de decisão 002) não mudou: a função de aviso é parâmetro de `estado.avancar`, não campo de `Servicos`.

- Testes rodados e resultado (com a saída colada):

  ```text
  == ruff check
  All checks passed!
  == ruff format --check
  133 files already formatted
  == mypy fabrica
  Success: no issues found in 34 source files
  == pytest testes
  ======================= 1200 passed in 76.03s (0:01:16) ========================
  ```

  Só os testes novos:

  ```text
  testes/test_correcoes_antes_do_ensaio.py ....................   [100%]
  20 passed in 13.44s
  ```

- Comandos executados: `scripts/verificar.sh`; `pytest` no arquivo novo e nos 5 testes que conferiam o comportamento corrigido; `ruff format`; `scripts/entregar.sh 027`. Nenhum comando da fábrica de verdade, nenhuma chamada à API da Claude nem ao modelo local.

- Lista de arquivos para `git add` e texto do commit:

```
.gitignore
fabrica/__main__.py
fabrica/comum/api_claude.py
fabrica/comum/arquivos.py
fabrica/comum/formatos.py
fabrica/comum/modelo_local.py
fabrica/conferencia/local.py
fabrica/erros_plantados.py
fabrica/estado.py
fabrica/estruturas.py
fabrica/fichas.py
fabrica/relatorios.py
fabrica/teste_conferentes.py
testes/test_correcoes_antes_do_ensaio.py
testes/test_api_claude.py
testes/test_estado.py
testes/test_fichas.py
testes/test_relatorios.py
testes/test_teste_conferentes.py
docs/briefs/brief_027_correcoes_antes_do_ensaio_2026-11-28.md
docs/docs/doc_027_correcoes_antes_do_ensaio_2026-11-28.md
docs/docs/pendencias_para_o_computador.md
docs/roteiros/roteiro_ensaio_2026-11-21.md
docs/PLAN.md

Brief 027: correções antes do ensaio

Trava contra dois comandos ao mesmo tempo, preparação que roda de novo e
janela de 24 horas, mais as correções aprovadas da auditoria independente:
esquema de resposta ajustado ao que a API aceita, arquivos ocultos do Mac
fora do congelamento, ensaio novo que anda com o anterior parado, ensaio
repetido por engano recusado, gasto registrado nos casos de queda, relatório
do ensaio só depois do teste, ficha nova quando a redação sai cortada duas
vezes, causa dos erros da API, retomada depois de Control+C, tempo limite no
modelo local, data impossível como fora do formato e linha cortada no
registro. O roteiro do ensaio acompanha as mudanças.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01BMQiEMeEMtQ7KS1eTbUzNX
```

- Pendências e decisões que ficaram abertas:
  1. **Linha cortada no registro (item 15):** o brief pedia, de início, gravar a quebra que falta; isso tornaria a linha cortada uma linha inválida e a leitura passaria a recusar o arquivo. O texto do brief foi corrigido antes da execução: o pedaço sem quebra, que a leitura já ignora, sai do fim do arquivo antes de acrescentar.
  2. **Arquivo oculto do Mac (item 5):** além da listagem, a conferência de mudança pendente pelo git também ignora `.DS_Store` e `._*`, porque um `.gitignore` sem a linha (como o da pasta temporária dos testes) faria o git acusar o arquivo novo.
  3. **`ensaio --novo` com o ensaio anterior sem arquivo mudado:** as peças do anterior continuam andando junto com as do novo, porque nada as para. Na prática, um ensaio novo vem depois de uma correção, que muda um arquivo congelado e para o anterior.
  4. **Janela no `config.toml`:** continua das 00:00 às 23:59, porque este brief não toca `config/`. Com a regra nova, 00:00 às 00:00 também valeria 24 horas; a troca não é necessária.
  5. **Porteiro como atalho do terminal (auditoria A4):** não é defeito no Mac do responsável, onde o porteiro é o arquivo `~/.local/bin/porteiro` (conferido em 2026-11-23). Sem mudança.
  6. **Modelo local errado duas vezes nos embargos (auditoria D8):** é a regra declarada da ARQUITETURA; ficou só o aviso no roteiro (seção 4.2), sem mudança de código.
  7. Próximo brief: a conferência dos textos de lei, só em `dados/`; depois, a integração do pedido #2 em `main`.

- Resumo, Doing, Backlog e Done do `docs/PLAN.md` atualizados: sim.
