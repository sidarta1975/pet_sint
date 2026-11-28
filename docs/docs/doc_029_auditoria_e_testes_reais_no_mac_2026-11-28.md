# Relatório do brief 029 — Auditoria e testes reais no Mac

- Data: 2026-11-28
- Brief: `docs/briefs/brief_029_auditoria_e_testes_reais_no_mac_2026-11-28.md`, gravado antes da execução.
- Executor: Claude Code (Opus 5.5) no Terminal do MacBook Pro M5, pasta `~/github/pet_sint`, ramo `auditoria-029`.
- Cópia de trabalho: `/tmp/pet_sint_teste/` (`git clone ~/github/pet_sint /tmp/pet_sint_teste`, no commit `6b444cd`); scripts em `/tmp/pet_sint_scripts/`. Nada foi gravado em `saida/` de `~/github/pet_sint`.
- **Estado: concluído em 2026-11-28.** O executor relatou e não corrigiu nada no repositório.

## Resultado em uma linha

13 dos 14 testes passaram (o R1 só depois de corrigir o ambiente); o R9 falhou. **O ensaio não passa como está:** o Opus 5.5 recusa o pedido de conferência (`stop_reason: refusal`, categoria `reasoning_extraction`) nas duas tentativas, e o `t2` reprova o ensaio. Gasto total da API: **US$ 0,038491**.

## Testes reais

### R1 — Gate no Mac: falhou na primeira vez (ambiente); passou depois da correção autorizada

Primeira execução:

```text
$ PATH="$HOME/github/pet_sint/.venv/bin:$PATH" scripts/verificar.sh
== ruff check
All checks passed!
== ruff format --check
140 files already formatted
== mypy fabrica
scripts/verificar.sh: linha 11: /Users/sidarta48/github/pet_sint/.venv/bin/mypy: Permission denied
saida do verificar.sh=126

$ ls -l .venv/bin/mypy .venv/bin/pytest .venv/bin/ruff
-rw-------@ 1 sidarta48  staff       215 28 nov 11:17 .venv/bin/mypy
-rw-------@ 1 sidarta48  staff       216 28 nov 11:17 .venv/bin/pytest
-rwxr-xr-x  1 sidarta48  staff  22246048 23 nov 18:27 .venv/bin/ruff
```

Os scripts de entrada do `.venv` (`mypy`, `pytest`, `pip`, `activate` e outros 10) foram regravados hoje às 11:17 com o modo 600, sem permissão de execução. O código estava verde pelo mesmo Python:

```text
$ .venv/bin/python -m mypy fabrica
Success: no issues found in 34 source files
$ .venv/bin/python -m pytest testes -q
1200 passed in 100.52s (0:01:40)
```

Com a autorização do responsável na sessão ("Eu rodo o chmod"), o executor deu permissão de execução aos 13 scripts afetados (`chmod u+x` em `.venv/bin/{dmypy,httpx2,idna,mypy,mypyc,pip,pip3,pip3.12,py.test,pygmentize,pytest,stubgen,stubtest}`; o `.venv` está fora do git) e rodou o gate de novo:

```text
$ PATH="$HOME/github/pet_sint/.venv/bin:$PATH" scripts/verificar.sh
...
======================= 1200 passed in 93.06s (0:01:33) ========================
saida=0
```

Resultado: **passou depois da correção do ambiente** (achado A2).

### R2 — Ambiente: passou com ressalva (porteiro com código 1)

```text
$ bash --version | head -1
GNU bash, versão 5.3.20(1)-release (aarch64-apple-darwin25.6.0)
$ which -a bash
/opt/homebrew/bin/bash
/bin/bash
$ .venv/bin/python --version
Python 3.12.14
$ ollama list
NAME                          ID              SIZE      MODIFIED
gemma4:12b-mlx                ded7a2735003    7.7 GB    4 days ago
gemma3:27b                    6be2e2ba6843    17 GB     4 days ago
gemma3:12b                    b92b218582c5    8.2 GB    6 weeks ago
(...)
$ porteiro cabe gemma3:27b --porta 11434 --json
{
  "modelo": "gemma3:27b",
  "cabe": false,
  "razao": "passa_do_maximo",
  "codigo_de_saida": 1,
  "bytes_necessarios": 22782118772,
  "modelo_que_sairia": "gemma3:12b",
  "soma_bytes": 26517029464,
  "teto_bytes": 27917287424,
  "modelos_carregados": 2,
  "max_modelos": 2,
  ...
}
porteiro: 1
$ porteiro status
Servidor pid 67762, ollama — porta 11434, Ollama 0.40.16
    gemma4:12b-mlx   16,8 GB  sai às 16:58
Servidor pid 1069, ollama — porta 11435, Ollama 0.40.11
    gemma3:12b    7,7 GB  sai às 16:57
Memória: 24,6 GB de 26,0 GB; 2 de 2 modelos
Conectados agora:
    cervello  porta 11435  (pid 25666, Python)
    trf6      porta 11434  (pid 27732, python3.12)
$ echo "[$ANTHROPIC_BASE_URL][$ANTHROPIC_CUSTOM_HEADERS]"
[][]
```

Bash 5, Python 3.12, `gemma3:27b` com o ID `6be2e2ba6843`, o começo do digest do `config.toml` (`6be2e2ba6843b925…eefe7d`), e variáveis vazias: passam. O porteiro respondeu **1**, porque outros dois projetos ocupavam a memória (achado A9). Pela regra do `~/.claude/CLAUDE.md`, o executor não rodou o modelo local e perguntou ao responsável, que mandou esperar (ver R10).

### R3 — Preparação real: passou

```text
$ cd /tmp/pet_sint_teste && python -m fabrica preparar
Arquivos fixos de `dados/` lidos no formato: 11 de 11.
Todo dispositivo citado em travas.json está na tabela.
nomes reservados em reais_proibidos.json: 0
Estrutura: 11 blocos, gravada em `saida/preparacao/peticao_inicial_jec_estrutura.json` e `.md`.
(...)
resumo em saida/preparacao/resumo.md
saida1=0
$ python -m fabrica preparar
(...)
Trecho da tabela: 12 dispositivos, cerca de 1305 tokens; 11 dispositivo(s) com par (mesmo diploma, mesmo assunto, função diferente).
resumo em saida/preparacao/resumo.md
saida2=0
```

### R4 — Ensaio aberto sem gasto: passou

```text
$ python -m fabrica ensaio
ensaio e01: 3 pedido(s) de ficha gravado(s): e01_peticao_inicial_jec_001, e01_embargos_declaracao_001, e01_manifestacao_ar_negativo_001
saida1=0
$ python -m fabrica ensaio
ensaio não abriu: o ensaio e01 ainda não foi aprovado; para abrir outro de propósito, use `python -m fabrica ensaio --novo`
saida2=1
```

### R5 — Esquemas aceitos pela API: passou (contagem de tokens)

Script `/tmp/pet_sint_scripts/r5_esquemas.py`: para cada modelo de `formatos.MODELOS_RESPOSTA`, um `Pedido` em memória com o modelo, o esforço e o teto da tarefa que o usa, contado por `ApiClaude.contar_tokens` (esquema por `anthropic.transform_schema`). `RespostaLocal` é do Ollama; foi contado no modelo do Opus só para ver o esquema aceito.

```text
ok    RespostaFichaInicial         ficha              claude-haiku-5-5     2668 tokens
ok    RespostaFichaEmbargos        ficha              claude-haiku-5-5     3382 tokens
ok    RespostaFichaManifestacao    ficha              claude-haiku-5-5     2021 tokens
ok    Extracao                     extracao           claude-haiku-5-5     2194 tokens
ok    RespostaChecklist            checklist          claude-haiku-5-5     1145 tokens
ok    RespostaLocal                conferencia_opus   claude-opus-5-5      504 tokens
ok    RespostaDesempate            conferencia_opus   claude-opus-5-5      571 tokens
ok    RespostaCopiaOpus            copia_com_erro     claude-opus-5-5      288 tokens
ok    RespostaVerificacao          verificacao_copia  claude-sonnet-5-5    674 tokens
falhas: 0
```

Ressalva: o envio de verdade (`messages.create`) só confirmou dois esquemas, `RespostaFichaManifestacao` (R7) e `RespostaVerificacao` (R8). Ver achado A5.

### R6 — Contagem dos três pedidos de ficha reais: passou

O `config.toml` não tem teto de entrada por tarefa; a comparação foi com o limite de preço do Haiku (`limite_entrada_tokens_do_preco = 100000`).

```text
e01_embargos_declaracao_001_ficha_t1: claude-haiku-5-5, esforço low, teto de saída 8000, partes ['instrucoes', 'trecho', 'ficha'], 16514 caracteres, 10350 tokens de entrada (abaixo de 100000)
e01_manifestacao_ar_negativo_001_ficha_t1: claude-haiku-5-5, esforço low, teto de saída 8000, partes ['instrucoes', 'trecho', 'ficha'], 11257 caracteres, 6866 tokens de entrada (abaixo de 100000)
e01_peticao_inicial_jec_001_ficha_t1: claude-haiku-5-5, esforço low, teto de saída 8000, partes ['instrucoes', 'trecho', 'ficha'], 18480 caracteres, 10466 tokens de entrada (abaixo de 100000)
```

### R7 — Chamada paga ao Haiku: passou

`ApiClaude.coletar` do pedido de ficha da manifestação, o menor (`/tmp/pet_sint_scripts/r7_haiku.py` e `r7_detector.py`):

```text
situacao: ok
modelo: claude-haiku-5-5 | parada: end_turn | tokens: entrada=6866 cache=0 raciocinio=1207 saida=1920
valida pelo modelo de resposta RespostaFichaManifestacao : sim
marca 'DOCUMENTO SINTÉTICO' no conteúdo: False
conferência da ficha pela fábrica (fichas.conferir): passou
blocos do bruto: ['thinking', 'text']
chamadas.jsonl: {"rodada":"e01","peca":"e01_manifestacao_ar_negativo_001","pedido":"e01_manifestacao_ar_negativo_001_ficha_t1","tarefa":"ficha","modelo":"claude-haiku-5-5","tokens_entrada":6866,"tokens_cache":0,"tokens_raciocinio":1207,"tokens_saida":1920,"custo_milionesimos":164660,"duracao_segundos":12.243633,"momento":"2026-11-28T19:00:51.560166Z"}
detector (regras.dado_real sobre a resposta inteira): item='dado_real' resposta='passa' quem='programa' trecho='nenhum dado real' divergencias=[]
```

A resposta é válida pelo modelo de resposta, passa na conferência da ficha e no detector, e o custo foi registrado. A marca não vem na ficha, e é assim por desenho: quem põe a linha "DOCUMENTO SINTÉTICO — FICTÍCIO" é `redacao.py`, no rascunho (ADR 001, item 13). Os identificadores vieram com `SINT-`. O Haiku, com esforço baixo, pensou 1.207 dos 1.920 tokens de saída.

### R8 — Chamada paga ao Sonnet: passou

Pedido de `verificacao_copia` montado por `ApiClaude.gravar_pedido`, com a seção "Verificação da cópia" de `instrucoes/plantar_erro.md` e uma peça fictícia curta, cuja cópia troca "VARA CÍVEL" por "VARA CRIMINAL" (`r8_sonnet.py`):

```text
pedido: saida/pedidos/z_r8_teste_v1_verificacao_copia_t1.json
situacao: ok | modelo: claude-sonnet-5-5 | parada: end_turn | tokens: entrada=2297 cache=0 raciocinio=0 saida=137
valida: item_apontado='competencia_enderecamento' descricao_erro='A peça foi endereçada à "2ª VARA CRIMINAL DA COMARCA DE CIDADE FICTÍCIA", mas a matéria é a citação da parte ré em um processo cível, e o juízo correto seria a vara cível.' outro_problema=False descricao_outro_problema=None
blocos: ['text']
chamadas.jsonl: {"rodada":"e01","peca":"z_r8_teste","pedido":"z_r8_teste_v1_verificacao_copia_t1","tarefa":"verificacao_copia","modelo":"claude-sonnet-5-5","tokens_entrada":2297,"tokens_cache":0,"tokens_raciocinio":0,"tokens_saida":137,"custo_milionesimos":596400,"duracao_segundos":2.985375,"momento":"2026-11-28T19:01:52.308396Z"}
```

### R9 — Chamada paga ao Opus: falhou (recusa), e a repetição única também

Pedido de `conferencia_opus` montado por `ApiClaude.gravar_pedido`, com `instrucoes/opus_desempate.md` inteira, dois itens em `risco_alto` (`cabimento` e `competencia_enderecamento`), o trecho da tabela da manifestação, a ficha do R7 e uma peça fictícia curta (`r9_opus.py`):

```text
itens: ['cabimento', 'competencia_enderecamento'] | pedido: saida/pedidos/z_r9_teste_v1_conferencia_opus_t1.json
situacao: recusa | modelo: claude-opus-5-5 | stop_reason: refusal | tokens: entrada=3860 cache=0 raciocinio=0 saida=0
```

No bruto da resposta:

```text
"stop_reason": "refusal",
"stop_details": {
  "category": "reasoning_extraction",
  "explanation": "This request was blocked as it seems to violate Anthropic's Terms of Service restrictions on reverse engineering or duplicating model outputs. (...)",
  "type": "refusal"
},
"content": [],
```

Repetição única permitida pelo brief, pelo caminho da própria fábrica (`gravar_pedido_igual`, o `t2` idêntico; `r9_opus_t2.py`):

```text
pedido: saida/pedidos/z_r9_teste_v1_conferencia_opus_t2.json | situacao: recusa
stop_reason: refusal | stop_details: {"category": "reasoning_extraction", ...} | tokens: entrada=3860 cache=0 raciocinio=0 saida=0
chamadas.jsonl: {"rodada":"e01","peca":"z_r9_teste","pedido":"z_r9_teste_v1_conferencia_opus_t2","tarefa":"conferencia_opus","modelo":"claude-opus-5-5","tokens_entrada":3860,"tokens_cache":0,"tokens_raciocinio":0,"tokens_saida":0,"custo_milionesimos":1544000,"duracao_segundos":1.847492,"momento":"2026-11-28T19:02:50.226246Z"}
```

O `stop_reason` foi `refusal`, com 0 tokens de saída; o custo de cada tentativa foi registrado (US$ 0,01544, só a entrada). A fábrica tratou a recusa como manda a ARQUITETURA §7.1 (situação `recusa`, que é fora do formato) e o registro funcionou. A falha é da instrução (achado A1).

### R10 — Modelo local real

Passou, às 17:10, depois de esperar a memória.

O porteiro deu 1 das 15:58 às 17:09, com o trf6 (11434) e o cervello (11435) usando modelos. O executor não rodou o teste e perguntou ao responsável, que mandou esperar. Às 17:10, com os dois servidores vazios, o porteiro respondeu 0:

```text
$ /opt/homebrew/bin/python3 /Users/sidarta48/github/porteiro_local/bin/porteiro cabe gemma3:27b --porta 11434 --json
{
  "modelo": "gemma3:27b",
  "cabe": true,
  "razao": "cabe",
  "codigo_de_saida": 0,
  ...
  "momento": "2026-11-28T17:10:07.240582-03:00",
  "soma_bytes": 0,
  ...
}
saida: 0
```

Pedido curto de conferente local, montado como `EtapaLocal.pedir` (a instrução real, os itens locais da manifestação, a ficha do R7 e uma peça fictícia curta), com `num_ctx` 16.384, enviado por `ModeloLocal.conferir` (`r10_local.py`):

```text
itens: ['coerencia', 'pecas_anteriores'] | num_ctx: 16384
tempo total (porteiro + Ollama): 19.8 s
resultado: rodou | causa: None | situacao: ok | fração do contexto: 0.174 | duração do envio: 19.6 s
respostas: itens=[ItemRespostaLocal(item='coerencia', resposta='passa', trecho='requer, com base no art. 248 do CPC, a renovação da citação pelo correio no mesmo endereço.'), ItemRespostaLocal(item='pecas_anteriores', resposta='passa', trecho='diante do aviso de recebimento negativo juntado em 18/11/2026, requer, com base no art. 248 do CPC, a renovação da citação pelo correio no mesmo endereço.')]
done_reason: stop | tokens: entrada=813 cache=0 raciocinio=0 saida=157
```

A resposta é válida por `RespostaLocal`. O esquema com `$defs` foi aceito no parâmetro `format` do Ollama. Os 19,6 s incluem a carga do modelo, que estava fora da memória.

### R11 — Erro da API com a causa: passou

`ApiClaude` com uma chave falsa, só nesta chamada, numa contagem de tokens (`r11_chave_falsa.py`):

```text
ErroApi: a API recusou o pedido: AuthenticationError (situação 401): authentication_error: invalid x-api-key (pedido req_011ChVqxzreGppwxwrfdV6JA)
chave falsa na mensagem: False
$ grep -rl "CHAVEFALSAR11" /tmp/pet_sint_teste
grep na cópia: 1 (1 = nenhum arquivo)
```

### R12 — Trava real: passou, com ressalva sobre o primeiro processo

Na cópia não há cartão pendente, e o `revisar` sem cartão sai na hora, sem esperar entrada; o cartão só existe depois da redação e da conferência pagas. O primeiro processo foi, por isso, um script que toma a trava pelo mesmo método do `executar` (`Arquivos.travar_comandos`) e espera uma linha na entrada (`r12_segura_trava.py`); o segundo foi o comando real. Houve uma segunda volta com o primeiro processo morto por `kill -9`:

```text
== revisar real sem cartão:
Nenhum cartão pendente.
código 0
trava tomada; esperando
== revisar --resumo com a trava tomada:
outro comando da fábrica está rodando: espere ele terminar e rode de novo.
código 3
trava solta
== revisar --resumo depois:
Nenhum cartão respondido.
código 0
outro comando da fábrica está rodando: espere ele terminar e rode de novo.
com trava: código 3
Nenhum cartão respondido.
depois do kill -9: código 0
```

### R13 — Arquivo oculto do Mac: passou

```text
$ touch dados/.DS_Store instrucoes/.DS_Store; git status --short
(nada)
$ ANTHROPIC_API_KEY="<chave falsa>" python -m fabrica avancar
avancar parou: a API recusou o pedido: AuthenticationError (situação 401): authentication_error: invalid x-api-key (pedido req_011ChVr3B4R1XBTM2uq2Aed6)
passo: e01_embargos_declaracao_001_v1 — ficha
código 2
== ocorrencias:
(sem ocorrencias.jsonl)
chave falsa em arquivo: 1 (1 = nenhum)
```

Nenhuma ocorrência de congelamento, e nada foi gasto. No repositório de verdade já existem `dados/.DS_Store`, `fabrica/.DS_Store`, `docs/.DS_Store` e `testes/.DS_Store` (vistos por `git status --ignored`), e por isso a correção 5 do brief 027 era necessária. A linha `passo:` saiu depois da mensagem de erro porque a saída passou por um cano (achado A12).

### R14 — Gasto total: passou

```text
e01_manifestacao_ar_negativo_001_ficha_t1 claude-haiku-5-5 6866 1920 164660 US$ 0.001647
z_r8_teste_v1_verificacao_copia_t1 claude-sonnet-5-5 2297 137 596400 US$ 0.005964
z_r9_teste_v1_conferencia_opus_t1 claude-opus-5-5 3860 0 1544000 US$ 0.015440
z_r9_teste_v1_conferencia_opus_t2 claude-opus-5-5 3860 0 1544000 US$ 0.015440
total: 3849060 milionésimos de centavo = US$ 0.038491
```

Quatro chamadas pagas: uma ao Haiku, uma ao Sonnet e duas ao Opus (a repetição única permitida). O total, **US$ 0,038491**, ficou abaixo do teto de US$ 0,10. O custo das recusas foi registrado de forma pessimista: toda a entrada, ao preço cheio.

## Auditoria

Gravidades do brief: **bloqueia o ensaio**, **gasta à toa**, **resultado errado**, **menor**.

### A1 — O Opus recusa a conferência: a frase "para treino de modelos de linguagem" — bloqueia o ensaio — confirmado na conferência; plausível nas outras tarefas

- Arquivos: `instrucoes/opus_desempate.md:3`; a mesma frase está em `instrucoes/plantar_erro.md:3` (seção "Cópia com erro", a que o Opus recebe), `instrucoes/redacao.md:3` e `instrucoes/ficha.md:3`. Tratamento: `fabrica/comum/api_claude.py:333` (recusa como fora do formato) e `fabrica/relatorios.py`, `conferir_ensaio` (qualquer `_t2` reprova o ensaio).
- Cenário (R9, reproduzido duas vezes): o pedido `conferencia_opus` volta com `stop_reason: refusal`, categoria `reasoning_extraction` ("reverse engineering or duplicating model outputs"), nas duas tentativas. No ensaio, os embargos são de risco alto: o Opus confere todos os itens, a resposta é recusada duas vezes, a peça é reprovada por formato (5.12.8) e o `t2` gravado reprova o `ensaio --fechar`. A cópia com erro (Opus, com a mesma frase) deve ter a mesma sorte, e com ela o caminho dos erros em miniatura. O Haiku aceitou `ficha.md` com a frase (R7), e o Sonnet do R8 recebeu só a seção da verificação, que não a traz. A frase é a causa mais provável, mas isso não foi provado: o executor não mandou pedido sem ela. A redação pelo Sonnet (risco médio e alto) com `redacao.md` não foi testada; o Sonnet 5.5 tem o mesmo classificador.
- Correção sugerida: tirar "para treino de modelos de linguagem" (e "escrita para treino…") das quatro instruções, deixando só "peça processual brasileira fictícia", e confirmar com uma chamada paga ao Opus e uma à redação do Sonnet antes do ensaio. A troca automática de modelo que a API sugere continua proibida (ARQUITETURA §7.1).

### A2 — Scripts do `.venv` sem permissão de execução — bloqueia o ensaio (ambiente, não código) — confirmado; resolvido na sessão com autorização

- Arquivos: `~/github/pet_sint/.venv/bin/{mypy,pytest,pip,...}` (fora do git); quem falhava era `scripts/verificar.sh:11`, e com ele `scripts/entregar.sh`.
- Cenário (R1): os 13 scripts foram regravados hoje às 11:17 com o modo 600. `verificar.sh` sai com 126 em `mypy`, o passo 1.1 do roteiro (gate verde) não passa e `entregar.sh` não commita. A data igual para todos sugere que alguma ferramenta recriou ou moveu o `.venv`. O `activate` também está em 600, mas o `source` não precisa de permissão de execução.
- Correção sugerida: feita nesta sessão com `chmod u+x` nos 13 scripts. Se acontecer de novo, recriar o `.venv` com `python3.12 -m venv .venv` e instalar o `pyproject.toml`.

### A3 — `t2` idêntico depois de uma recusa do classificador — gasta à toa — confirmado

- Arquivo: `fabrica/comum/api_claude.py:333-334`, com `fabrica/estado.py:308` (`_gravar_t2`).
- Cenário (R9): a recusa do classificador de segurança se repete no `t2` igual. Cada recusa cobra a entrada inteira (US$ 0,0154 num pedido curto; numa peça inteira do Opus, várias vezes isso), e o segundo envio não tem chance de passar.
- Correção sugerida: decisão do responsável, porque muda a regra declarada de 7.1 ("recusa é tratada como fora do formato"). Uma opção: com `stop_details.category` presente, ir direto ao destino de 5.12.8, sem `t2`.

### A4 — O digest do `config.toml` nunca é conferido no Ollama — resultado errado — plausível

- Arquivo: `fabrica/comum/modelo_local.py:119-121` (`disponivel_na_configuracao` só vê se o digest não está vazio) e `:152-170` (`conferir` envia só a etiqueta).
- Cenário: um `ollama pull gemma3:27b` (ou outro projeto da máquina que o faça) troca o modelo por outra versão com a mesma etiqueta, e a conferência local segue com um modelo diferente do declarado e congelado, sem nenhum aviso.
- Correção sugerida: antes de `conferir`, comparar o digest de `/api/tags` (só leitura) com o do `config.toml`; se diferir, o modelo local fica indisponível, com a causa registrada.

### A5 — Dos esquemas, só dois passaram por um envio de verdade — resultado errado — plausível

- Arquivo: `fabrica/comum/api_claude.py:185-193` (`_saida`).
- Cenário: no R5, a contagem de tokens aceitou os 9 esquemas, mas ela não garante que o envio aceite o esquema: a saída estruturada tem limites próprios de complexidade, conferidos só no `messages.create`. Só `RespostaFichaManifestacao` e `RespostaVerificacao` passaram por envio; `RespostaDesempate` foi recusado antes da resposta. Um erro 400 por esquema vira `ErroApi` e para o `avancar` inteiro em toda execução (`fabrica/__main__.py:119-121`).
- Correção sugerida: no brief da correção do A1, incluir um envio curto com `RespostaFichaInicial`, `RespostaFichaEmbargos`, `Extracao`, `RespostaChecklist`, `RespostaDesempate` e `RespostaCopiaOpus`, dentro de um teto de gasto declarado.

### A6 — Roteiro com a contagem antiga do gate — menor — confirmado

- Arquivo: `docs/roteiros/roteiro_ensaio_2026-11-21.md:29` e `:59` ("1180 passed").
- Cenário: o gate tem hoje 1.200 testes (R1). O texto "ou mais" da linha 59 evita uma parada indevida, mas a tabela da linha 29 confunde.
- Correção sugerida: trocar para "1200 passed".

### A7 — O `.zip` do ensaio fica na raiz do repositório e trava a entrega seguinte — menor — plausível

- Arquivos: `docs/roteiros/roteiro_ensaio_2026-11-21.md:152`; `scripts/entregar.sh` (a conferência "arquivo alterado ou novo fora do manifesto" lista todo arquivo não rastreado) e `.gitignore` (sem `*.zip`).
- Cenário: depois do ensaio, `ensaio_e01.zip` fica não rastreado em `~/github/pet_sint`; o `entregar.sh` do brief seguinte recusa ("fora do manifesto: ensaio_e01.zip"). A fábrica não é afetada, porque `mudanca_pendente` só olha `fabrica/`, `dados/`, `instrucoes/`, `config/` e `pyproject.toml`.
- Correção sugerida: acrescentar `*.zip` ao `.gitignore`, ou gravar o `.zip` numa pasta já ignorada.

### A8 — A trava recusa também os comandos só de leitura — menor — confirmado

- Arquivo: `fabrica/__main__.py:234` (toda chamada de `executar` toma a trava, inclusive `revisar --resumo`).
- Cenário (R12): com um `avancar` longo rodando, o responsável não consegue ver os cartões respondidos (`revisar --resumo`), que não grava nada.
- Correção sugerida: deixar `revisar --resumo` fora da trava.

### A9 — O roteiro não diz o que fazer com o porteiro em 1 — menor — confirmado

- Arquivo: `docs/roteiros/roteiro_ensaio_2026-11-21.md:70-73`.
- Cenário (R2): o `gemma3:27b` (22,8 GB) só cabe no teto de 26 GB com os dois servidores vazios. Hoje o trf6 (11434) e o cervello (11435) mantinham modelos carregados e renovavam a saída ("sai às 16:58", depois "17:02", "17:06"). O roteiro manda não começar sem "resposta: 0", mas não diz que isso exige encerrar os outros projetos antes, sem mexer no Ollama.
- Correção sugerida: no item 1.2, encerrar antes os programas que usam o Ollama (trf6, cervello, lex_hub e afins) e esperar o `porteiro status` mostrar a memória livre.

### A10 — A janela das 00:00 às 23:59 deixa um minuto de fora — menor — plausível

- Arquivo: `config/config.toml:97-99`, com `fabrica/estado.py` (`dentro_da_janela`).
- Cenário: depois da correção 3 do brief 027, início igual ao fim vale 24 horas, mas o `config.toml` continua com o fim às 23:59. Um passo local entre 23:59 e 00:00 cai fora da janela: a peça média ou alta espera, e a contagem das 72 horas ou dos 7 dias começa sem motivo real.
- Correção sugerida: `fim = "00:00"`, antes do ensaio, porque `config/` é congelado.

### A11 — `preparar` apaga a preparação antes de conferir os dados — menor — plausível

- Arquivo: `fabrica/estruturas.py:326` (`limpar_preparacao` é a primeira linha de `preparar`).
- Cenário: com um erro em `dados/`, `preparar` apaga `saida/preparacao/` e sai com erro antes de gravar as estruturas; uma rodada aberta para na redação, que lê `saida/preparacao/<tipo>_estrutura.json`. Com o congelamento, mudar `dados/` já para a rodada, e por isso o risco prático é baixo.
- Correção sugerida: limpar só depois de validar `dados/`, logo antes de gravar.

### A12 — As linhas `passo:` ficam presas no buffer quando a saída passa por um cano — menor — confirmado

- Arquivo: `fabrica/__main__.py:96`, `:104` e `:107` (`avisar=print`, sem `flush`).
- Cenário (R13): com `avancar | tee` ou a saída redirecionada, as linhas de progresso só saem no fim, depois das mensagens de erro; o objetivo da correção 14 do brief 027 se perde. No Terminal direto, como manda o roteiro, a saída sai linha a linha.
- Correção sugerida: `avisar=lambda t: print(t, flush=True)`.

### As 15 correções do brief 027, uma a uma

| # | Correção | Faz o que o brief diz? | Criou outro defeito? |
|---|---|---|---|
| 1 | Trava dos comandos | Sim (R12: código 3, e a trava solta no fim e depois de `kill -9`) | Recusa também os comandos só de leitura (A8) |
| 2 | `preparar` repetível | Sim (R3) | Apaga antes de validar (A11) |
| 3 | Janela de 24 horas | Sim, no código | O `config.toml` ficou em 23:59 (A10) |
| 4 | Esquema por `transform_schema` | Sim na contagem (R5) e em 2 envios (R7, R8) | Cobertura incompleta dos envios (A5) |
| 5 | Arquivo oculto do Mac | Sim (R13); `mudanca_pendente` também o ignora | Não encontrado |
| 6 | Ensaio novo com o anterior parado | Sim, pela leitura de `estado.avancar` e de `comando_avancar` | Não encontrado |
| 7 | Ensaio repetido recusa sem `--novo` | Sim (R4) | Não |
| 8 | Gasto não registrado | Sim: `max_retries=0` no cliente (`__main__.py:78`), tempo limite no envio vira pausa, e a resposta gravada sem registro é registrada | Não encontrado |
| 9 | Relatório do ensaio só depois do teste | Sim, pela leitura de `relatorios.gerar` | Não |
| 10 | Redação cortada duas vezes troca a ficha | Sim, pela leitura de `fichas.repor_falhas_de_formato` | Não |
| 11 | Causa dos erros da API | Sim (R11: tipo, mensagem e identificador; a chave não aparece) | Não |
| 12 | Pedido já gravado é reaproveitado | Sim; os nomes levam a tentativa, então pedido diferente nunca cai no mesmo nome (inclusive na troca de tipo da vaga do Opus) | Não encontrado |
| 13 | `erros` pula a peça sem extração | Sim, pela leitura de `pecas_base` | Não |
| 14 | Linha por passo e tempos limite | Sim (R13 mostrou `passo:`; 900 s no Ollama e 60 s no porteiro) | Saída presa no buffer quando há cano (A12) |
| 15 | Data impossível e linha cortada | Sim, pela leitura (`_data_real`; `acrescentar_linha` corta o pedaço sem quebra) | Não encontrado |

### O que é próprio do Mac

- Caminhos: tudo é resolvido a partir de `RAIZ = Path(__file__).resolve().parent.parent`; a cópia em `/tmp/pet_sint_teste` (`/private/tmp`) rodou sem ajuste.
- Bash: `/usr/bin/env bash` resolve para o Homebrew 5.3.20 neste Terminal; o `/bin/bash` 3.2 vem depois no `PATH`.
- `fcntl.flock`: funciona no APFS (R12).
- Fim de linha: os arquivos são lidos e gravados em UTF-8 com `\n`; nenhum problema visto.
- Nomes com acento: nenhum arquivo rastreado tem nome fora do ASCII (`git ls-files` sem resultado); `mudanca_pendente` aceita o nome entre aspas do `git status`.
- Arquivos ocultos: `.DS_Store` e `._*` ficam fora da listagem e da mudança pendente (R13). A trava `saida/.trava_dos_comandos` fica em `saida/`, fora do congelamento.

### O roteiro, comando a comando

| Roteiro | O que o programa faz | Situação |
|---|---|---|
| 1.1 `verificar.sh` "1180 passed" | 1200 passed | A6; e A2, já resolvido |
| 1.2 porteiro "resposta: 0" | `ModeloLocal` espera até 15 minutos com o código 1 | A9 |
| 1 `preparar`, repetível | Repetível (R3) | Confere |
| 2 `ensaio`; repetido, recusa | R4 | Confere |
| 3 `avancar` com `passo:` e `avancar: N passo(s).` | `__main__.py:96` e `:122` | Confere; bloqueado pelo A1 nos embargos e na cópia com erro |
| 4 e 7 `revisar` até "Nenhum cartão pendente." | `revisao.py:533` | Confere |
| 5 e 6 `erros`, "erros: amostras sorteadas em ..." | `__main__.py:275` | Confere; a cópia do Opus depende do A1 |
| 8 a 10 `testar`, "testar: resultado em ..." | `__main__.py:334` | Confere |
| 12 `relatorio` só depois do teste | `relatorios.gerar` recusa antes | Confere |
| 13 `ensaio --fechar` | Qualquer `_t2` reprova | Reprova pelo A1 |
| 6 `zip` na raiz | Arquivo não rastreado | A7 |

## RELATÓRIO FINAL

- Brief executado: 029 — Auditoria e testes reais no Mac (Fase 12, preparação).

- Arquivos criados:
  - `docs/docs/doc_029_auditoria_e_testes_reais_no_mac_2026-11-28.md` — este relatório;
  - `docs/briefs/brief_029_auditoria_e_testes_reais_no_mac_2026-11-28.md` — o brief, já na pasta antes da sessão;
  - fora do repositório: a cópia `/tmp/pet_sint_teste/` (apagada no fim) e os scripts `/tmp/pet_sint_scripts/r5_esquemas.py`, `r6_contagem.py`, `r7_haiku.py`, `r7_detector.py`, `r8_sonnet.py`, `r9_opus.py`, `r9_opus_t2.py`, `r10_local.py`, `r11_chave_falsa.py` e `r12_segura_trava.py`.

- Arquivos alterados (com resumo da mudança em uma linha cada): nenhum do repositório. Fora dele, com a autorização do responsável na sessão: permissão de execução (`chmod u+x`) em 13 scripts de `~/github/pet_sint/.venv/bin/` (achado A2).

- Arquivos preservados literalmente na área afetada: todo o repositório, inclusive `fabrica/`, `dados/`, `instrucoes/`, `config/`, `testes/`, `scripts/` e `docs/PLAN.md`. O `saida/` de `~/github/pet_sint` não foi criado nem tocado.

- Testes rodados e resultado (com a saída colada): a saída de cada teste está na seção "Testes reais". Gate depois da correção do ambiente:

  ```text
  == ruff check
  All checks passed!
  == ruff format --check
  140 files already formatted
  == mypy fabrica
  Success: no issues found in 34 source files
  == pytest testes
  ======================= 1200 passed in 93.06s (0:01:33) ========================
  ```

  Placar: 13 de 14 passaram (R1 depois da correção do ambiente; R2 e R12 com ressalva); falhou o R9 (recusa do Opus).

- Comandos executados: `scripts/verificar.sh` (duas vezes); `python -m mypy fabrica` e `python -m pytest testes`; `bash --version`, `python --version`, `ollama list`, `porteiro cabe gemma3:27b --porta 11434 --json` e `porteiro status` (várias vezes); `git clone ~/github/pet_sint /tmp/pet_sint_teste`; na cópia, `python -m fabrica preparar` (2), `ensaio` (2), `revisar` e `revisar --resumo` (4), `avancar` com chave falsa (1); os scripts de `/tmp/pet_sint_scripts/`; `chmod u+x` nos 13 scripts do `.venv`; `scripts/entregar.sh 029`. Chamadas pagas: 4 (Haiku 1, Sonnet 1, Opus 2: a chamada e a repetição única), US$ 0,038491 no total. Contagens de tokens: 18, sem custo (9 no R5, 3 no R6, 4 antes das chamadas pagas e 2 com a chave falsa).

- Lista de arquivos para `git add` e texto do commit:

```
docs/briefs/brief_029_auditoria_e_testes_reais_no_mac_2026-11-28.md
docs/docs/doc_029_auditoria_e_testes_reais_no_mac_2026-11-28.md

Brief 029: auditoria e testes reais no Mac

Testes reais na máquina de produção, numa cópia de trabalho, com quatro
chamadas pagas (US$ 0,038). O Opus 5.5 recusa a conferência
(reasoning_extraction) nas duas tentativas, o que reprova o ensaio; a
causa provável é a frase "para treino de modelos de linguagem" nas
instruções. Relatório com os 14 testes, 12 achados e a revisão das 15
correções do brief 027, sem nenhuma correção no código.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```

- Pendências e decisões que ficaram abertas:
  1. **A1 (bloqueia o ensaio):** brief de correção das quatro instruções, com uma chamada paga de confirmação ao Opus (conferência e cópia com erro) e ao Sonnet (redação), antes do ensaio.
  2. **A3:** decisão do responsável sobre o `t2` depois de uma recusa do classificador, porque muda a regra declarada da ARQUITETURA §7.1.
  3. **A4, A5, A7 a A12:** correções pequenas, que podem ir no mesmo brief do A1, antes do ensaio; o A10 é no `config.toml`, congelado.
  4. **A6 e A9:** ajustes no roteiro.
  5. **A2:** se o `.venv` perder a permissão de novo, recriá-lo.
  6. `docs/PLAN.md` não foi atualizado: o brief proíbe alterar arquivos do repositório além deste relatório, e o manifesto leva só o brief e o relatório. O próximo brief registra o 029 no Done e o A1 como bloqueio.
  7. Divergência com o AGENTS §6, que proíbe o executor de gastar API e usar o modelo local: exceção expressa do brief, aprovada pelo responsável em 2026-11-28, cumprida dentro dos limites (três modelos, uma repetição, US$ 0,038 de US$ 0,10).

- Resumo, Doing, Backlog e Done do `docs/PLAN.md` atualizados: não. O brief 029 proíbe alterar o repositório além do relatório (pendência 6).
