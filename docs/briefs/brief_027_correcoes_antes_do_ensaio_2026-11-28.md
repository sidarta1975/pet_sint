# Brief 027 — Correções antes do ensaio

- Fase: 12 — Ensaio de três peças (PLANO §4), preparação. Roda antes do ensaio (brief 024).
- Objetivo: corrigir os defeitos que fariam o ensaio falhar, travar, gastar à toa ou dar resultado errado, aprovados pelo responsável em 2026-11-28: três mudanças decididas na conversa e as correções da auditoria independente (`auditoria_codigo_fable_v1_2026-11-28.md`, no Projeto); ajustar o roteiro do ensaio às mudanças; tirar da lista de pendências o CEP e os feriados.
- Seções a ler: AGENTS §4, §6 e §8; ARQUITETURA §5.12 (toda), §7 e §8; registros de decisão 001 e 002; o roteiro `docs/roteiros/roteiro_ensaio_2026-11-21.md`.
- Arquivos que pode criar:
  - `testes/test_correcoes_antes_do_ensaio.py` — um teste por correção, com os nomes do quadro abaixo;
  - `docs/briefs/brief_027_correcoes_antes_do_ensaio_2026-11-28.md` (este brief);
  - `docs/docs/doc_027_correcoes_antes_do_ensaio_2026-11-28.md` (o relatório).
- Arquivos que pode alterar:
  - `fabrica/__main__.py`, `fabrica/estado.py`, `fabrica/fichas.py`, `fabrica/estruturas.py`, `fabrica/relatorios.py`, `fabrica/erros_plantados.py`, `fabrica/teste_conferentes.py`, `fabrica/conferencia/local.py`, `fabrica/comum/arquivos.py`, `fabrica/comum/api_claude.py`, `fabrica/comum/modelo_local.py` e `fabrica/comum/formatos.py`, só no que o quadro abaixo pede;
  - os testes existentes que conferem exatamente o comportamento corrigido (por exemplo, o esquema enviado à API, ou `preparar` recusando a segunda execução), sem afrouxar nenhuma outra asserção;
  - `.gitignore` — acrescentar `.DS_Store`;
  - `docs/roteiros/roteiro_ensaio_2026-11-21.md` — os ajustes da seção "Roteiro";
  - `docs/docs/pendencias_para_o_computador.md` e `docs/PLAN.md`.
- Arquivos que não pode tocar: `dados/`, `instrucoes/`, `config/`, `scripts/`, `AGENTS.md`, `docs/PLANO.md`, `docs/ARQUITETURA.md`.
- Teste de aceite (escrito antes do código): `testes/test_correcoes_antes_do_ensaio.py`, com um teste por linha do quadro, e o gate inteiro verde.
- Critério de conclusão: gate verde; cada correção do quadro com o seu teste; roteiro ajustado; pendências de CEP e feriados retiradas.
- Fora do escopo: dividir os arquivos grandes (decidido: depois do MVP); conferir os textos de lei (brief próprio, depois deste); rodar o ensaio; qualquer chamada à API ou ao modelo local.
- Depende de: 026.

**Regras deste brief**

**Decisões do responsável (2026-11-28) que este brief aplica:**
- o CEP e as datas (feriados) são irrelevantes para gerar petições sintéticas: as pendências da conferência das faixas de CEP e dos feriados duvidosos saem da lista, sem mudar o código nem os dados;
- todas as correções vão antes do ensaio, porque qualquer mudança no código depois dele obriga a um ensaio novo;
- a divisão dos arquivos grandes fica para depois do MVP.

**Quadro das correções**

| # | Correção | O que fazer | Teste |
|---|---|---|---|
| 1 | Trava contra dois comandos ao mesmo tempo | `executar` toma uma trava exclusiva do sistema (`fcntl.flock`, sem espera) num arquivo `saida/.trava_dos_comandos`, por um método novo de `arquivos.py`, e a mantém até o comando terminar. Se outro comando já tem a trava, recusa com "outro comando da fábrica está rodando: espere ele terminar e rode de novo" e código 3. O sistema solta a trava sozinho quando o processo termina, falha ou é interrompido | `test_segundo_comando_recusa_enquanto_o_primeiro_roda`, `test_trava_solta_depois_do_comando` |
| 2 | `preparar` pode rodar de novo | `estruturas.preparar` apaga, antes de gravar, os arquivos de `saida/preparacao/`, por um método novo de `arquivos.py` restrito a essa pasta. É a segunda exceção à regra de nunca sobrescrever (ADR 001, item 4): a preparação não guarda medida | `test_preparar_roda_duas_vezes` |
| 3 | Janela de 24 horas | em `estado.dentro_da_janela`, início igual ao fim vale como 24 horas | `test_janela_com_inicio_igual_ao_fim_vale_24_horas` |
| 4 | Esquema de resposta aceito pela API (auditoria A1) | `api_claude._saida` envia o esquema passado por `anthropic.transform_schema`, a função do SDK que ajusta o esquema ao que a API aceita (tira `minimum`, `maximum` e `pattern` e os põe na descrição). O pedido gravado e a validação estrita pelo Pydantic na resposta não mudam | `test_esquema_enviado_sem_restricoes_recusadas` |
| 5 | Arquivo oculto do Mac (auditoria A2) | `arquivos.listar` ignora `.DS_Store` e arquivos que começam com `._`; `.gitignore` ganha `.DS_Store` | `test_ds_store_nao_conta_como_arquivo_congelado` |
| 6 | Ensaio novo anda com o anterior pelo meio (auditoria A3) | em `estado.avancar`, a rodada cujo congelamento falha é pulada (com a ocorrência de sempre) e as outras seguem; o resumo traz a lista de rodadas paradas, e o `avancar` só deixa de coletar o banco e o teste por corte de gasto. O comando avisa cada rodada parada numa linha | `test_ensaio_novo_anda_com_o_anterior_parado` |
| 7 | Ensaio aberto duas vezes por engano (auditoria B1) | `fichas.abrir_ensaio` recusa abrir enquanto houver ensaio não aprovado, dizendo qual, salvo com `ensaio --novo`, que abre de propósito | `test_ensaio_repetido_recusa_sem_novo` |
| 8 | Gasto não registrado (auditoria B2) | (a) tempo limite de leitura no envio (`anthropic.APITimeoutError`) não é reenviado sozinho: vira pausa, com o aviso de que o pedido pode ter sido cobrado; a contagem de tokens, que não cobra, continua com as novas tentativas; (b) ao achar resposta gravada sem linha em `chamadas.jsonl`, `coletar` registra a chamada com os tokens da própria resposta | `test_tempo_limite_no_envio_vira_pausa_sem_reenvio`, `test_resposta_gravada_sem_registro_registra_o_custo` |
| 9 | Relatório do ensaio antes do teste (auditoria C1) | `relatorios.gerar` recusa o relatório de uma rodada de ensaio enquanto não existir o resultado do teste dos conferentes dela | `test_relatorio_do_ensaio_recusa_sem_o_teste` |
| 10 | Peça que some (auditoria C2) | `fichas.repor_falhas_de_formato` trata também o destino `ficha_nova_na_casa`, pela mesma `descartar_e_trocar`, com a causa "redação fora do formato duas vezes" | `test_redacao_cortada_duas_vezes_gera_ficha_nova` |
| 11 | Erros da API sem a causa (auditoria D1) | a descrição do erro leva, além do nome e da situação, o tipo e a mensagem do erro da API e o identificador do pedido, que não contêm a chave; erro interno passageiro (`anthropic.InternalServerError`) entra nas novas tentativas; o `avancar` mostra `ErroApi` numa linha, com código 2 | `test_erro_da_api_mostra_a_causa`, `test_erro_500_tem_nova_tentativa` |
| 12 | Control+C entre o pedido e o marcador (auditoria D2) | ao gravar um pedido (`gravar_pedido`, `gravar_pedido_igual`, o `t2` de `estado.py`, o pedido local e o retorno da ficha), se o arquivo do pedido já existe, ele é reaproveitado, e só se grava o marcador | `test_interrupcao_entre_pedido_e_marcador_retoma` |
| 13 | `erros` sem a extração (auditoria D3) | `erros_plantados.pecas_base` deixa de fora a peça sem extração da primeira versão | `test_erros_pula_peca_sem_extracao` |
| 14 | Espera calada e Ollama sem tempo limite (auditoria D4) | `estado.avancar` recebe uma função de aviso opcional e escreve uma linha por passo ("passo: <peça> — <etapa>"); o comando passa `print`, também para o banco e o teste; o pedido ao Ollama tem tempo limite de 900 segundos e a consulta ao porteiro, de 60; o estouro vira modelo local indisponível, como qualquer falha | `test_avancar_escreve_uma_linha_por_passo`, `test_ollama_com_tempo_limite` |
| 15 | Data impossível e linha cortada (auditoria D5 e D6) | as datas da extração (`DataParcial`) passam a ser conferidas como data real: data impossível é resposta fora do formato; `acrescentar_linha` tira do fim do arquivo o pedaço de linha sem quebra (gravação interrompida, que a leitura já ignora) antes de acrescentar, para a linha nova não emendar nele | `test_data_impossivel_e_fora_do_formato`, `test_linha_cortada_nao_estraga_a_seguinte` |

A interface das etapas (registro de decisão 002) não muda: a função de aviso é parâmetro de `estado.avancar`, e não campo de `Servicos`.

**Roteiro.** Ajustar `docs/roteiros/roteiro_ensaio_2026-11-21.md`:
- passos 4 e 7: repetir `revisar` até aparecer "Nenhum cartão pendente.";
- passo 12 só depois de o passo 10 mostrar o resultado (o programa também recusa antes);
- na seção 1.2, conferir que `echo $ANTHROPIC_BASE_URL $ANTHROPIC_CUSTOM_HEADERS` sai vazio (auditoria D7);
- dizer que o `avancar` escreve uma linha por passo, que a trava recusa um segundo comando e que o ensaio novo se abre com `ensaio --novo`;
- se o modelo local responder errado duas vezes nos embargos, aquele ensaio acabou: levar o caso à conversa (auditoria D8, sem mudança de código);
- tirar o aviso de apagar `saida/preparacao` antes de rodar `preparar` de novo.

**Pendências.** No arquivo único, marcar como dispensadas pelo responsável em 2026-11-28 as linhas das faixas de CEP e dos feriados duvidosos, e como resolvida a da janela de 24 horas.

**Achado que não é defeito.** O porteiro como atalho do terminal (auditoria A4): no Mac ele é o arquivo `~/.local/bin/porteiro`, conferido em 2026-11-23. Registrar no relatório, sem mudança.
