# Relatório do brief 036 — Interface de revisão e correção em dois campos

Data: 2026-12-03 · Ramo: `base-032` · Executor: Claude Code (Opus 5.5), no Mac do responsável.

Antes do 036, como pedido, as duas decisões do responsável sobre as pendências 1 e 2 do brief 035 foram registradas e entregues por `scripts/entregar.sh 035` (commits `0cefc56` e `2be4918`). A regra 11 fica em `instrucoes/base_redacao.md`. Na pergunta ao conferente, "sim" quer dizer que a petição está certa.

## Como o senhor usa (em linguagem simples)

1. No Terminal: `cd ~/github/pet_sint` e `uv run python -m fabrica revisar --rodada b01`. A página abre no navegador.
2. Aprove ou reprove cada trecho. Ao reprovar, preencha o motivo, a versão correta ou os dois. Cada decisão é salva na hora, no mesmo formulário `_revisao.md` que o Terminal usa.
3. Clique em "Aplicar revisão". A página mostra quantos trechos o agente vai olhar e o custo estimado; confirme.
4. Ao terminar, os trechos que o agente mudou aparecem no filtro "Atualizados pelo agente", com o antes e o depois, a justificativa e a correção que causou a mudança, para o senhor conferir.
5. Para fechar a página, volte ao Terminal e aperte `Ctrl` e `C` juntos.

## RELATÓRIO FINAL

- Brief executado: 036 — Interface de revisão e correção em dois campos (`docs/briefs/brief_036_interface_de_revisao_e_correcao_em_dois_campos_2026-12-03.md`).
- Arquivos criados:
  - `fabrica/interface/__init__.py`
  - `fabrica/interface/servidor.py`: o servidor (`http.server`), só em 127.0.0.1, na primeira porta livre a partir de 8765. Tem as rotas da seção 1 e recusa escrita fora de `peticoes_para_aprovar/` e de `saida/`.
  - `fabrica/interface/revisao.html`: a página, em JavaScript simples, sem biblioteca externa e sem internet, com a fonte do sistema. Reproduz o modelo aprovado e acrescenta o filtro, a vista "por parte da petição", o antes e o depois dos trechos atualizados pelo agente, a janela de estimativa com o aviso acima de US$ 5,00 e o andamento consultado a cada 2 segundos.
  - `fabrica/atualizacao.py`: as versões da petição (`r<n>`), a versão correta aplicada literalmente, a escolha dos trechos que o agente olha, a tarefa `atualizar_trecho`, as regras do programa, a conferência completa e a estimativa de custo.
  - `instrucoes/atualizar_trecho.md`, com o texto exato do brief.
  - `testes/test_interface.py`: testes 1 a 7.
  - `testes/test_atualizacao.py`: testes 8 a 17, mais `test_divergencia_do_programa_pede_de_novo`.
  - `docs/briefs/brief_036_interface_de_revisao_e_correcao_em_dois_campos_2026-12-03.md`
  - este relatório.
- Arquivos alterados (com resumo da mudança em uma linha cada):
  - `fabrica/revisao_trechos.py`: o formulário lê e grava a linha `Versão correta:`, e reprovar exige o motivo, a versão correta ou os dois. Ganhou `salvar_decisao`, `atualizar_pasta` (a pasta de aprovação na versão mais nova), `estimar` e a confirmação antes de gastar. O `aplicar` agora aplica a versão correta e chama a atualização das petições parecidas; a reconferência usa a versão mais nova; o resultado ganhou novas seções.
  - `fabrica/base.py`: `regras_do_programa` (as regras sem a conferência da marcação e sem API), `conferir_peticao` (a conferência completa de uma petição pronta), `contexto` e `Parada` públicos; `_programa` passa a usar a mesma função de regras.
  - `fabrica/elementos.py`: `Historico.substituido`, para o evento `atualizado_por_correcao` tirar o trecho dos oferecidos, e `faixas`, que acha as linhas de cada parte marcada.
  - `fabrica/__main__.py`: `revisar --rodada bNN` abre a página, e `revisar` sem argumentos continua como antes. `revisao --aplicar` mostra a estimativa e pede `s` para seguir.
  - `fabrica/comum/formatos.py`: tarefa `atualizar_trecho`, evento `atualizado_por_correcao`, `RespostaAtualizacao`, `OrigemVersao`, `AtualizacaoTrecho`, `OrigemConcluida` e `ConfigRevisao`.
  - `config/config.toml`: `[tarefas.atualizar_trecho]` (opus, medium, 8000) e `[revisao]` (`porta_inicial = 8765`, `aviso_estimativa_centavos = 500`).
  - `instrucoes/classificar_correcao.md`: a frase da seção 5, no fim.
  - `testes/test_base.py`: o cliente falso ganhou a fila `atualizacoes` e a resposta padrão "mantem".
  - `testes/test_revisao_trechos.py`: o `_aplicar` passou a responder `s` à confirmação, a mensagem de erro de reprovar sem campo mudou e, no teste 13, a contagem de pedidos inclui o trecho de B03 olhado pelo agente.
  - `docs/ARQUITETURA.md`: versão 15, seção 7.8 e os comandos da seção 8.
  - `ESTADO_ATUAL_pet_sint.md`: versão 5, decisões 1 a 6 do 036, a peça nova e o gate.
  - `CONTEXT_pet_sint.md`: a linha do 036.
  - `LEIA-ME.md`: o comando `revisar`, em uma linha.
- Arquivos preservados literalmente na área afetada: `.claude/`, `scripts/`, `docs/PLANO.md`, `docs/adr`, `fabrica/revisao.py` (a revisão às cegas do comando `revisar` sem argumentos), `testes/conftest.py`, `instrucoes/base_redacao.md` e `instrucoes/base_conferencia.md`. `saida/` não foi tocada: nenhuma revisão foi aplicada. Nenhum texto de petição foi editado à mão.
- Testes rodados e resultado (com a saída colada):
  - Testes antes do código. Com os dois arquivos de teste escritos e o código ainda inexistente:

    ```
    ERROR testes/test_atualizacao.py
    ERROR testes/test_interface.py
    !!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!!
    ```
  - Gate no repositório (`scripts/verificar.sh`):

    ```
    testes/test_interface.py ...........                                     [ 86%]
    testes/test_revisao_trechos.py .....................                     [ 95%]
    ======================= 1385 passed in 108.02s (0:01:48) =======================
    ```
  - Gate numa cópia limpa: os arquivos do `git ls-files`, mais os novos ainda fora do git, numa pasta temporária, com o ambiente do projeto.

    ```
    $ uv run --project ~/github/pet_sint ruff check fabrica testes
    All checks passed!
    $ uv run --project ~/github/pet_sint ruff format --check fabrica testes
    79 files already formatted
    $ uv run --project ~/github/pet_sint mypy fabrica
    Success: no issues found in 40 source files
    $ uv run --project ~/github/pet_sint pytest testes -q
    1385 passed in 112.84s (0:01:52)
    ```
- Comandos executados:
  - `scripts/entregar.sh 035`, com as decisões sobre as pendências do 035.
  - `uv run pytest testes/test_atualizacao.py testes/test_interface.py`, primeiro vermelho e depois verde.
  - `uv run ruff check`, `uv run ruff format` e `uv run mypy fabrica`.
  - `scripts/verificar.sh`.
  - O gate na cópia limpa.
  - "No Mac", passo 1: `uv run python -m fabrica revisar --rodada b01`, que respondeu `revisar: página em http://127.0.0.1:8765/ (Ctrl+C aqui no Terminal encerra)`.
    - `GET /api/rodadas` devolveu `{"rodadas": [{"rodada": "b01", "peticoes": 3, "trechos": 56, "revisados": 0}], "inicial": "b01"}`.
    - As petições são B01 (23 trechos), B03 (17) e B11 (16).
    - A página foi vista no navegador com as três petições, "56 a revisar" e os cartões, sem nenhum clique.
  - "No Mac", passo 2: o servidor foi encerrado com o sinal de `Ctrl+C` e respondeu `revisar: encerrado.`. Nenhuma revisão foi aplicada e a API não foi chamada: `saida/correcoes/` continua sem existir.
- Lista de arquivos para `git add` e texto do commit:

  Primeira entrega: commits `8cfdee7` (código) e `adcf19d` (documentos), com os 22 arquivos do brief. O manifesto abaixo é o da segunda entrega, a das correções depois da primeira abertura.

```
fabrica/interface/revisao.html
testes/test_interface.py
docs/docs/doc_036_interface_de_revisao_e_correcao_em_dois_campos_2026-12-03.md

Brief 036: botão Salvar correção, aviso de alteração não salva e campo do motivo sem rolagem lateral
```

- Pendências e decisões que ficaram abertas:
  1. **O comando `revisar` já existia.** Desde o brief 020, ele é a revisão às cegas da esteira, e o AGENTS §8 o protege. Ficou assim:
     - `revisar` sem argumentos continua o de antes;
     - `revisar --rodada bNN` abre a página.

     O "sem `--rodada`, todas as rodadas" do brief não foi ligado ao comando, porque mudaria o comando antigo. Para compensar, a página lista todas as rodadas com pasta e, havendo mais de uma, mostra um seletor de rodada no título. Se o senhor quiser outro nome ou outra opção, é um brief.
  2. **A trava de rede dos testes.** O `testes/conftest.py` (brief 006) bloqueia toda conexão TCP, inclusive para 127.0.0.1, e não está na lista do 036. Por isso, nos testes da página:
     - o servidor é criado de verdade, numa porta de teste em 127.0.0.1;
     - cada pedido HTTP chega a ele por um par de sockets locais, que a trava permite, pelo mesmo caminho de uma conexão aceita (`finish_request`).

     O teste 1 confere o endereço e a troca de porta.
  3. **Quais trechos o agente olha numa orientação ou pergunta.** O brief diz "todos os trechos do mesmo elemento, dentro do alcance (elemento, tipo de peça ou todas)". Ficou: sempre o mesmo elemento; com alcance `tipo_de_peca`, só no mesmo tipo de peça. Assim, `elemento` e `todas` olham o mesmo conjunto.
     - Trecho `sem_codigo`: só o do mesmo tipo de peça, porque partes sem código de tipos diferentes não se comparam.
     - Versão correta: o mesmo elemento, em todos os tipos de peça.
  4. **Fórmula obrigatória da petição inteira.** Com alcance `tipo_de_peca` ou `todas`, ela não aponta um trecho, e o agente não olha nada. A petição que a viola continua indo para "a refazer" pela reconferência do 035, que agora roda sobre a versão mais nova.
  5. **A estimativa é feita antes da classificação.** Para a correção ainda não classificada, ela conta os trechos do mesmo elemento. Uma regra do programa pode olhar menos trechos; com alcance `todas`, pode olhar trechos de outros elementos. A estimativa é pessimista: teto de saída, uma conferência por trecho e tokens contados pelos caracteres, sem chamar a API. O Terminal só pede confirmação quando há custo; só aprovações, sem custo, aplicam direto.
  6. **A versão correta do responsável fica "aprovo" no formulário.** O brief manda trecho alterado voltar a "a revisar", mas essa versão foi escrita pelo próprio senhor e recebe `aprovado_pelo_responsavel`, como o brief manda. Os trechos mudados pelo agente voltam a "a revisar", marcados "atualizado pelo agente".
  7. **"Divergência" na atualização** é só o que o programa acha na petição nova e não achava na anterior; o mesmo critério vale para os avisos da versão correta. Erros antigos não bloqueiam a troca.
  8. **Linhas recusadas no motivo e na versão correta:** as que começam com `## `, `<!--`, `### Trecho `, `Decisão:`, `Motivo:` ou `Versão correta:`, porque quebrariam o formulário ou as partes da petição. A página recusa ao salvar; o Terminal acusa o erro ao aplicar, sem aplicar nada. Se o agente devolver um trecho com essas linhas, o trecho fica "a revisar pelo senhor".
  9. **Arquivos, campos e eventos além dos nomeados no brief:**
     - `saida/correcoes/atualizacoes.jsonl` (cada trecho olhado) e `origens_concluidas.jsonl` (retomada sem repetir pedidos);
     - os modelos `OrigemVersao`, `AtualizacaoTrecho`, `OrigemConcluida` e `ConfigRevisao`;
     - a seção `[revisao]` do `config.toml`, com a porta 8765 e o aviso de US$ 5,00, que são valores do brief;
     - o id do exemplo novo é `<código>_<rodada>r<n>_<caso>_<parte>`;
     - no evento `atualizado_por_correcao` causado por versão correta, o `item` é o id do exemplo da versão, porque não há correção `K`.
  10. **A página segura a trava de comandos da fábrica** (brief 027) enquanto está aberta. Com ela aberta, `revisao --aplicar` no Terminal é recusado; o caminho pelo Terminal vale com a página fechada.
  11. **Petições já refeitas numa rodada nova** (`--refazer`) não saem da lista de alvos. O brief só exclui as reprovadas pelo responsável e a própria petição.
  12. **Ao encerrar pelo sinal**, o `uv run` devolveu o código 1, porque o sinal chegou também a ele; o programa tratou o `Ctrl+C` e escreveu `revisar: encerrado.`. Nada muda para o uso.
  13. **A página não foi usada para decidir no Mac**, como pede a seção "No Mac". Aprovar, reprovar e aplicar estão cobertos pelos testes 3 a 7 e 8 a 17.
- Resumo, Doing, Backlog e Done do `docs/PLAN.md` atualizados: não (desde o brief 030, o estado fica em `ESTADO_ATUAL_pet_sint.md` e `CONTEXT_pet_sint.md`, atualizados).

## Correções depois da primeira abertura (2026-12-03)

Decididas pelo responsável depois de abrir a página. Só mudaram `fabrica/interface/revisao.html` e `testes/test_interface.py`; o servidor e o formulário `_revisao.md` ficaram como estavam.

1. **Botão "Salvar correção"** no quadro de reprovação, depois de "O que o agente vai fazer". Fica ativo só quando há texto num dos dois campos e o texto ainda não foi salvo. Ao clicar, grava no formulário `_revisao.md` pela mesma rota de antes (`POST /api/decisao`).
2. **Aviso no cartão.** Depois de salvar, aparece "Correção salva às HH:MM". Ao mudar um campo, o aviso passa a "Alterações não salvas" e o botão volta a ficar ativo. Uma reprovação salva antes de a página abrir aparece só como "Correção salva", porque o formulário não guarda o horário.
3. **O salvamento ao sair do campo continua.** O pé do cartão diz: "Salva ao clicar em Salvar correção ou ao sair do campo." O botão não tira o cursor do campo, para que o clique não salve duas vezes.
4. **Fechar ou recarregar a página com alteração não salva:** o navegador avisa antes (`beforeunload`).
5. **Aprovar continua salvando na hora**, com o aviso "Aprovado: vira modelo deste trecho…" no cartão.
6. **O campo "Motivo do erro" quebra a linha dentro dele**, sem rolagem lateral (`white-space: pre-wrap`, `overflow-wrap: anywhere`, `overflow-x: hidden`). Ele passou a ter 3 linhas, como o da versão correta: com 2, o texto de exemplo não cabia e aparecia a barra de rolagem mesmo com o campo vazio.

Testes escritos antes do código: `test_pagina_tem_salvar_correcao_e_aviso_de_saida` e `test_campo_do_motivo_quebra_linha_sem_rolagem_lateral`. Eles conferem o HTML servido; o gate não roda navegador.

```
FAILED testes/test_interface.py::test_pagina_tem_salvar_correcao_e_aviso_de_saida
FAILED testes/test_interface.py::test_campo_do_motivo_quebra_linha_sem_rolagem_lateral
2 failed, 11 passed in 6.04s
```

Depois do código:

```
13 passed in 6.12s
```

Gate (`scripts/verificar.sh`):

```
All checks passed!
172 files already formatted
Success: no issues found in 40 source files
======================= 1387 passed in 119.29s (0:01:59) =======================
```

Conferido no navegador, numa cópia temporária do projeto (servidor na porta 8766), para não gravar nada no formulário de verdade:
- o quadro abre com o botão apagado;
- um motivo longo quebra a linha dentro do campo, sem rolagem lateral;
- o aviso "Alterações não salvas" aparece, e o clique em "Salvar correção" grava `Decisão: reprovo` e o motivo no formulário da cópia, com "Correção salva às 02:27".

O aviso de saída não foi acionado no navegador: abriria uma janela do navegador que trava a automação. O formulário `peticoes_para_aprovar/b01/B01_revisao.md` de verdade não mudou. A página que o responsável deixou aberta no Terminal, na porta 8765, não foi tocada; como o servidor lê o `revisao.html` a cada abertura, basta recarregar a página para ver as correções.

## Recomendação de execução

Executado pelo Opus 5.5, como os briefs 032 a 035.
