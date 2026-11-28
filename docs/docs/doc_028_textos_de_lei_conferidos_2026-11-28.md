# Relatório do brief 028 — Textos de lei conferidos na fonte oficial

- Data: 2026-11-28
- Brief: `docs/briefs/brief_028_textos_de_lei_conferidos_2026-11-28.md`, gravado antes da execução.
- Executor: sessão do Claude Code na nuvem, ramo `claude/project-thread-t7c3zg`.
- **Estado: concluído em 2026-11-28.**

## RELATÓRIO FINAL

- Brief executado: 028 — Textos de lei conferidos na fonte oficial (Fase 12, preparação).

- Arquivos criados:
  - `docs/briefs/brief_028_textos_de_lei_conferidos_2026-11-28.md` — este brief;
  - `docs/docs/doc_028_textos_de_lei_conferidos_2026-11-28.md` — este relatório.

- Arquivos alterados (com resumo da mudança em uma linha cada):
  - `dados/normas/tabela_normas.json` — Lei 9.099, art. 18, III ("sendo necessário") e CDC, art. 18 ("com a indicações"), como no texto oficial; sufixo "(a conferir na fonte)" retirado dos 56; `data_conferencia` 2026-11-28 nos 56; `versao` "2026-11-28-conferida-1";
  - `docs/docs/pendencias_para_o_computador.md` — conferência dos 56 textos resolvida;
  - `docs/PLAN.md` — Resumo, Done e Pendências de Sidarta Borges.

- Arquivos preservados literalmente na área afetada: `fabrica/`, `instrucoes/`, `config/`, `testes/`, `scripts/` e os demais arquivos de `dados/`.

- Testes rodados e resultado (com a saída colada):

  ```text
  == ruff check
  All checks passed!
  == mypy fabrica
  Success: no issues found in 34 source files
  == pytest testes
  ======================= 1200 passed in 82.86s (0:01:22) ========================
  ```

- Comandos executados: a conferência, por JavaScript só de leitura nas quatro páginas oficiais do Planalto, abertas no navegador do Mac do responsável (o Planalto recusa a conexão da nuvem); `scripts/verificar.sh`; `scripts/entregar.sh 028`.

- Lista de arquivos para `git add` e texto do commit:

```
dados/normas/tabela_normas.json
docs/briefs/brief_028_textos_de_lei_conferidos_2026-11-28.md
docs/docs/doc_028_textos_de_lei_conferidos_2026-11-28.md
docs/docs/pendencias_para_o_computador.md
docs/PLAN.md

Brief 028: textos de lei conferidos na fonte oficial

Os 56 textos da tabela de normas foram conferidos nas páginas oficiais do
Planalto: 54 conferem e 2 foram corrigidos (Lei 9.099, art. 18, III, e
CDC, art. 18), com a aprovação do responsável. A marca "a conferir na
fonte" sai, e a data da conferência passa a 2026-11-28.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01BMQiEMeEMtQ7KS1eTbUzNX
```

- Pendências e decisões que ficaram abertas:
  1. O CDC, art. 18, traz no texto oficial o erro de concordância "com a indicações"; a tabela o copia como está, por decisão do responsável.
  2. A Lei 9.099, art. 3º, II, ainda remete ao art. 275, II, do Código de Processo Civil de 1973; o texto oficial é esse, e a tabela o mantém.
  3. Próximo passo: a integração do pedido #2 em `main` e a atualização da pasta do Mac.

- Resumo, Doing, Backlog e Done do `docs/PLAN.md` atualizados: sim.
