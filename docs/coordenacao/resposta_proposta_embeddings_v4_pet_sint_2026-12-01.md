# Resposta à proposta de embeddings (01/12/2026, versão 4) — pet_sint, 2026-12-01

Conferido só por leitura no repositório `sidarta1975/pet_sint`, ramo `main`, commit `e049cfa` (2026-11-28). Nenhum código, configuração ou dado foi alterado.

## 1. Situação real do embedding neste projeto

**O pet_sint não usa embedding.** A única comparação entre textos da fábrica é a semelhança textual por trechos de cinco palavras. Ela não usa modelo nenhum. O `bge-m3` aparece só no plano, como recurso previsto para o piloto, depois do MVP.

| Item | Situação real | De onde saiu |
|---|---|---|
| Modelo e versão | Nenhum. Nenhuma dependência de embedding; as únicas são `anthropic`, `pydantic` e `python-docx` | `pyproject.toml` |
| Onde roda | Não roda. O modelo local (`gemma3:27b`) só é chamado para gerar texto, nas rotas `/api/chat` e `/api/tags` do Ollama, nunca na de embedding | `fabrica/comum/modelo_local.py`, constantes `CAMINHO_CONVERSA` e `CAMINHO_TAGS` |
| Janela por trecho | Não se aplica | — |
| Tamanho do vetor | Não se aplica | — |
| Unidade | Não há vetor. A semelhança compara a peça inteira com cada peça já aprovada do mesmo tipo e da mesma rodada | `fabrica/conferencia/semelhanca.py` |
| Consolidação do vetor do documento | Não há. A semelhança é o índice de Jaccard exato (em frações) entre os conjuntos de trechos de cinco palavras das duas peças, depois de tirar a marca, os títulos dos blocos e os marcadores de nome e de OAB, com o texto em minúsculas sem acento. Reprova a partir de 0,85 | `fabrica/conferencia/semelhanca.py`; `config/config.toml`, seção `[semelhanca]` (`limite = 0.85`, `palavras_por_trecho = 5`); `docs/ARQUITETURA.md`, §5.6 |
| Modelo e método gravados em cada vetor | Não há vetor | — |
| Modelo de reserva | Nenhum, nem de embedding nem de geração. O `config.toml` tem um modelo local só, travado pelo digest | `config/config.toml`, seção `[modelo_local]` |
| Volume de vetores | Zero | — |
| Volume de documentos | No repositório, zero: o ensaio ainda não rodou. A saída das peças fica em `saida/`, fora do git, e não pôde ser conferida (seção 7) | `.gitignore`; `ESTADO_ATUAL_pet_sint.md`, seção 2 |
| Banco | Não há banco de dados: tudo são arquivos JSON e Markdown em pastas | `docs/ARQUITETURA.md`, abertura |
| Onde o `bge-m3` aparece | Só no plano, como "Semelhança por vetores (`bge-m3`) e calibração dos limites", na etapa do piloto | `docs/PLANO.md`, linha 183 |

**Uso futuro já decidido.** O responsável decidiu criar um banco de elementos de petição (partes da peça com uma só função), com busca por semelhança. Ele vai gerar vetores. Esse banco ainda não tem brief.

## 2. Correções aos dados da proposta

| Onde | O que a proposta diz | Dado real |
|---|---|---|
| Seção 2, linha do pet_sint | `bge-m3`, no Ollama, janela de cerca de 8 mil tokens, vetor de 1024, unidade "peças próprias" | Nenhum modelo de embedding, nada no Ollama além da geração de texto, nenhum vetor. A semelhança é textual, por Jaccard exato de trechos de cinco palavras (`fabrica/conferencia/semelhanca.py`, `config/config.toml`) |
| Seção 3, E4, quadro "Situação de cada projeto" | "trf6, pet_sint: já estão no modelo de referência" | O pet_sint não está em modelo nenhum. O `bge-m3` só aparece no plano (`docs/PLANO.md`, linha 183) |
| Seção 7, linha E4 | pet_sint "confirma" | Não há o que confirmar. A decisão está na seção 3 desta resposta |

**Provável origem do erro:** a resposta do pet_sint à proposta de coordenação (30/11/2026, itens A3 e A5) afirmou que o pet_sint usa o `bge-m3` para a "semelhança de argumento". A afirmação veio do plano, não do código, e está errada. Esta resposta a corrige.

## 3. Decisões

| Padrão | Decisão | Fundamento |
|---|---|---|
| E1 | Aceita | Hoje não há vetor. O primeiro vetor, no banco de elementos, já nasce com o modelo e a versão, a versão do método e a unidade, porque o banco vai durar entre rodadas e precisa saber de onde veio cada vetor. |
| E2 | Aceita | Também vale a partir do banco de elementos. O elemento é vetorizado inteiro, com o tamanho conferido pelo tokenizador do modelo; elemento que não couber é dividido sem perder texto, com o método registrado. Elementos de petição costumam caber com folga numa janela de 8 mil tokens. |
| E3 | Não se aplica | As peças do pet_sint são escritas do zero e não colam ementas nem acórdãos: citam só dispositivos da tabela de normas conferida (`dados/normas/tabela_normas.json`). O banco de elementos já separa a peça por função, de modo que cada vetor mede uma coisa só. |
| E4 | Aceita | Quando o banco de elementos existir, o modelo será o `bge-m3`. Não há modelo atual a trocar nem motivo concreto para divergir da referência. |
| E5 | Aceita | Se o pet_sint buscar no pandora_96 ou em outro acervo, gera a consulta com o modelo e o método do índice de lá, e apresenta os resultados de cada acervo separados. Enquanto o pandora_96 não aplicar o E3, o pet_sint consulta lá por parágrafo, nunca pelo vetor do documento inteiro, que está contaminado pela transcrição. |
| E6 | Não se aplica | Não há modelo nem consolidação atuais a comparar. A primeira escolha segue o E4. A qualidade da busca no banco de elementos será medida no brief do banco, não pelo teste de troca. |
| E7 | Aceita | Não há reserva hoje. O banco de elementos não terá modelo de reserva: sem o `bge-m3`, a geração de vetores para e a ocorrência é registrada. É a mesma regra que a fábrica já aplica ao modelo local, cujo digest é conferido no Ollama antes do uso. |
| E8 | Não se aplica | O pet_sint não está entre os projetos sem embedding da lista. Ele vai adotar vetores por decisão própria (banco de elementos), não por causa desta proposta. |

## 4. Separação entre caso e transcrição (E3), se aceita ou adaptada

Não se aplica (seção 3). Hoje nenhum uso deste projeto consome vetor de documento, e as peças não trazem transcrição de jurisprudência. Por isso, não há números a fixar nem contagem de cobertura a fazer.

## 5. Soluções deste projeto que servem aos outros

- solução reaproveitável: semelhança entre documentos sem modelo, por Jaccard exato de trechos de cinco palavras, depois de tirar a marca, os títulos fixos e os marcadores, para detectar quase cópia sem ocupar o Ollama — `fabrica/conferencia/semelhanca.py`
- solução reaproveitável: antes de usar o modelo local, o programa confere no Ollama (`/api/tags`) se o digest é o do `config.toml`; se não for, o modelo fica indisponível, sem troca silenciosa. A mesma conferência serve ao E1 e ao E7 para modelos de embedding — `fabrica/comum/modelo_local.py`

## 6. Execução proposta

Nenhum brief agora. Quando o responsável aprovar o banco de elementos, a ordem é:

1. **Brief do banco de elementos.** Já inclui E1, E2, E4 e E7: o `bge-m3`, a marca de modelo, método e unidade em cada vetor, a divisão conferida pelo tokenizador e nenhum modelo de reserva. **Ocupa o Ollama compartilhado** quando gera vetores. O `bge-m3` é pequeno, mas a geração consulta o porteiro antes, como o modelo local da fábrica já faz.
2. **Brief da busca em outros acervos (E5), só se a busca no pandora_96 for aprovada.** A consulta no índice do pandora_96 usa o modelo de lá, o `multilingual-e5-large`, que roda dentro do programa e não ocupa o Ollama. Isso exige acrescentar uma dependência ao pet_sint, o que fica para esse brief.

## 7. Pendências e limites desta resposta

- **Peças em `saida/`:** a pasta fica fora do git e só existe no Mac do responsável. Não foi conferida. Pelo `ESTADO_ATUAL_pet_sint.md`, o ensaio não rodou, e não há peça produzida.
- **Ollama:** não conferi se o `bge-m3` está instalado no Ollama do Mac. Esta resposta não depende disso; o brief do banco confere.
- **Outros repositórios:** o pandora_96 e o `~/github/referencias` não foram lidos. O que esta resposta diz sobre o pandora_96 (modelo `multilingual-e5-large`, vetor por parágrafo) vem da própria proposta.
- **Brief 031:** o texto do brief 031, guardado no Project e ainda fora do repositório, chama a semelhança de "MinHash". O código usa o Jaccard exato, sem MinHash (`fabrica/conferencia/semelhanca.py`). A correção vai numa versão nova do brief 031, depois da aprovação desta resposta.
