# Relatório do brief 037 — Sugestão de elemento validada pelo responsável

Data: 2026-12-03 · Ramo: `base-032` · Executor: Claude Code (Opus 5.5), no Mac do responsável.

## Como o senhor usa (em linguagem simples)

1. Para as petições já feitas, rode uma vez:

   ```
   uv run python -m fabrica elementos --sugerir --rodada b01
   ```

   Confira o custo mostrado e confirme. Antes, feche a página de revisão (`Ctrl+C` no Terminal dela): com ela aberta, a fábrica recusa outro comando.
2. Abra a página de revisão e clique em "Sugestões de elemento".
3. Aprove ou recuse cada sugestão. Ao recusar, escreva na observação o motivo, se quiser.
4. Nas próximas rodadas, as sugestões aparecem sozinhas na página.

## RELATÓRIO FINAL

- Brief executado: 037 — Trecho sem elemento: sugestão da IA, validada pelo responsável (`docs/briefs/brief_037_sugestao_de_elemento_validada_pelo_responsavel_2026-12-03.md`).
- Arquivos criados:
  - `fabrica/sugestao_elemento.py`: tem cinco partes.
    - O pedido `sugerir_elemento` e a conferência da resposta.
    - Código recusado vira `criar_novo`, e o código do elemento novo é o próximo livre da família, contando os pendentes.
    - Os eventos.
    - A validação: aprovar, recusar ou desfazer, e repetir a decisão não muda nada.
    - O complemento do catálogo, com cópia do anterior, e a ligação dos trechos, no banco e no formulário.
  - `instrucoes/sugerir_elemento.md`, com o texto exato do brief.
  - `testes/test_sugestao_elemento.py`, com os testes 1 a 11; o 4 roda em duas variações.
  - `docs/briefs/brief_037_sugestao_de_elemento_validada_pelo_responsavel_2026-12-03.md`.
  - Este relatório.
- Arquivos alterados (com resumo da mudança em uma linha cada):
  - `fabrica/comum/formatos.py`: tarefa `sugerir_elemento`; `FichaSugerida`, `ItemSugestao`, `RespostaSugestaoElemento`, `EventoSugestao`, `LiberacaoElemento`, `ElementoNovo`, `ComplementoCatalogo`; eventos do banco `elemento_atribuido` e `atribuicao_desfeita`.
  - `config/config.toml`: `[tarefas.sugerir_elemento]`, com opus, medium e 8000.
  - `fabrica/elementos.py`: `ler_catalogo_gravado` e `ler_mapa` somam o complemento aprovado; `Banco.atribuicoes` e `Banco.codigo_de` dão o código que vale para o trecho; a escolha de exemplos usa esse código.
  - `fabrica/base.py`: a sugestão na produção, depois de cada petição aprovada; a seção "Sugestões de elemento" no relatório da rodada; os exemplos oferecidos e o banco do pedido pelo código que vale.
  - `fabrica/revisao_trechos.py`: os blocos do formulário trazem o código atribuído; `renomear_trechos` troca só o título do trecho, com cópia em `.historico/`.
  - `fabrica/interface/servidor.py`: `GET /api/sugestoes` e `POST /api/sugestao`; as sugestões pendentes de cada petição; o código que vale nos trechos e nos parecidos.
  - `fabrica/interface/revisao.html`: o filtro "Sugestões de elemento (N)", a contagem na lista de petições e o cartão de sugestão. O cartão tem a ação em linguagem simples, a ficha completa, os trechos cobertos, a justificativa, a "Observação" e os botões "Aprovar sugestão" e "Recusar sugestão", além de "Desfazer…" com confirmação. O espaço do "Desfazer" fica sempre reservado, também nos cartões de trecho.
  - `fabrica/__main__.py`: `elementos --sugerir --rodada bNN`, com a estimativa e a confirmação no Terminal.
  - `fabrica/atualizacao.py`: o marcador da parte trocada pelo agente mantém o código original (`sem_codigo`). Está fora da lista do brief; ver a pendência 1.
  - `testes/test_base.py`: o cliente falso ganhou a fila `sugestoes`, com a resposta padrão "criar elemento novo".
  - `docs/ARQUITETURA.md` (versão 16, seção 7.9 e o comando na seção 8), `ESTADO_ATUAL_pet_sint.md` (versão 6 e as decisões 1 a 5), `CONTEXT_pet_sint.md` (a linha do 037) e `LEIA-ME.md` (o comando).
- Arquivos preservados literalmente na área afetada:
  - `dados/elementos/catalogo_v7.json`, `dados/elementos/mapa_tipos.json` e `docs/referencias/elementos_peticoes_catalogo_v7_2026-12-01.md`; o teste 10 confere os bytes do catálogo e do mapa;
  - `testes/conftest.py`, `.claude/`, `scripts/`, `docs/PLANO.md`, `docs/adr` e `fabrica/revisao.py`.

  Os formulários de revisão do responsável (`peticoes_para_aprovar/b01/`) e `saida/` não foram tocados.
- Testes rodados e resultado (com a saída colada):
  - Testes escritos antes do código, com o código ainda inexistente:

    ```
    ERROR testes/test_sugestao_elemento.py
    !!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
    ```
  - Depois do código: `28 passed` (`test_sugestao_elemento.py` e `test_interface.py`).
  - Gate (`scripts/verificar.sh`):

    ```
    All checks passed!
    176 files already formatted
    Success: no issues found in 41 source files
    ======================= 1410 passed in 177.60s (0:02:57) =======================
    ```
  - Gate numa cópia limpa (os arquivos do `git ls-files` mais os novos):

    ```
    All checks passed!
    81 files already formatted
    Success: no issues found in 41 source files
    1410 passed in 204.45s (0:03:24)
    ```
- Comandos executados:
  - `uv run pytest`, `uv run ruff`, `uv run mypy fabrica`, `scripts/verificar.sh`, o gate na cópia limpa e `scripts/entregar.sh 037`.
  - Conferência no navegador, numa cópia temporária do projeto (servidor na porta 8766), com uma sugestão de exemplo gravada só na cópia, sem API. O filtro mostrou o cartão. A aprovação trocou o título dos dois trechos (B01, trecho 19, e B03, trecho 13) e manteve a decisão "aprovo". O complemento ganhou a liberação e o elemento novo, e "Desfazer aprovação da sugestão", com a confirmação, voltou tudo ao que era. Os botões não mudam de lugar.
  - "No Mac": **não rodado**, como pedido. O executor parou antes de confirmar. O comando é `uv run python -m fabrica elementos --sugerir --rodada b01`. A rodada `b01` tem 2 trechos sem elemento, `sem_codigo_b01_B01_19` e `sem_codigo_b01_B03_13`: serão 2 chamadas, uma por petição.
- Lista de arquivos para `git add` e texto do commit:

```
fabrica/sugestao_elemento.py
fabrica/elementos.py
fabrica/base.py
fabrica/revisao_trechos.py
fabrica/atualizacao.py
fabrica/interface/servidor.py
fabrica/interface/revisao.html
fabrica/__main__.py
fabrica/comum/formatos.py
config/config.toml
instrucoes/sugerir_elemento.md
testes/test_sugestao_elemento.py
testes/test_base.py
docs/briefs/brief_037_sugestao_de_elemento_validada_pelo_responsavel_2026-12-03.md
docs/docs/doc_037_sugestao_de_elemento_validada_pelo_responsavel_2026-12-03.md
docs/ARQUITETURA.md
ESTADO_ATUAL_pet_sint.md
CONTEXT_pet_sint.md
LEIA-ME.md

Brief 037: sugestão de elemento para trecho sem elemento, validada pelo responsável
```

- Pendências e decisões que ficaram abertas:
  1. **`fabrica/atualizacao.py` foi alterado fora da lista do brief.** Com o código validado valendo nos blocos, a troca de trecho pelo agente (brief 036) reescreveria o marcador `sem_codigo` com o código novo, e a conferência de estrutura recusaria a troca. A mudança são três linhas: o marcador mantém o código da parte.
  2. **A família do elemento novo.** O brief manda "o próximo número livre da família", mas a ficha da resposta não traz a família. A ficha ganhou o campo `familia` (C, D, E, G, H, I, J ou K), e o índice do catálogo no pedido é agrupado por família. A instrução da IA é a do brief, sem mudança; o campo aparece no formato da resposta.
  3. **Código recusado pelo programa vira `criar_novo` sem ficha**, com a recusa na justificativa, porque a IA não escreveu ficha. Essa sugestão não pode ser aprovada: a página diz "a IA não escreveu a ficha. Recuse para que ela sugira de novo". O código só é reservado quando há ficha.
  4. **O marcador na petição continua `sem_codigo`.** O código validado vale pelo banco (`elemento_atribuido`) e aparece no título do trecho no formulário; o texto da petição não muda. As regras do programa das correções, que leem os marcadores, continuam vendo `sem_codigo` nesses trechos.
  5. **O complemento é regravado** a cada validação, com a cópia do anterior em `saida/elementos/.historico/`. É uma exceção declarada à regra de não sobrescrever em `saida/`, como o `rodadas.json`.
  6. **Eventos e campos além dos nomeados:**
     - `validacao_desfeita` em `sugestoes.jsonl`, que o "desfazer" do brief exige;
     - `atribuicao_desfeita` no banco;
     - o campo `pedido` nos eventos, para a retomada sem pedir de novo;
     - o motivo do evento do banco traz o número da validação, porque o banco não grava duas vezes um evento igual.
  7. **Quando a IA erra na produção** (pausa ou corte durante a sugestão), o comando `base` para como numa coleta, e a retomada é por `elementos --sugerir`. O caso já tem desfecho e não é refeito.
  8. **Recusar uma sugestão aprovada** é permitido, como a troca de decisão do 036: os trechos voltam a ficar sem elemento.
  9. **A página do responsável, aberta no Terminal, segura a trava de comandos.** Para rodar `elementos --sugerir`, ela precisa ser fechada antes. Depois da entrega, ela precisa ser reiniciada para mostrar as sugestões, porque o servidor aberto roda o programa antigo.
- Resumo, Doing, Backlog e Done do `docs/PLAN.md` atualizados: não (desde o brief 030, o estado fica em `ESTADO_ATUAL_pet_sint.md` e `CONTEXT_pet_sint.md`, atualizados).

## Recomendação de execução

Executado pelo Opus 5.5, como os briefs 032 a 036.
