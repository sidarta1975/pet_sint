# Brief 028 — Textos de lei conferidos na fonte oficial

- Fase: 12 — Ensaio de três peças (PLANO §4), preparação. Roda antes do ensaio (brief 024).
- Objetivo: gravar na tabela de normas o resultado da conferência dos 56 textos na fonte oficial, feita em 2026-11-28, e as duas correções aprovadas pelo responsável.
- Seções a ler: AGENTS §3 e §4 (peça só cita dispositivo da tabela); PLANO §4 (Fase 7); brief 014 (tabela de normas).
- Arquivos que pode criar:
  - `docs/briefs/brief_028_textos_de_lei_conferidos_2026-11-28.md` (este brief);
  - `docs/docs/doc_028_textos_de_lei_conferidos_2026-11-28.md` (o relatório).
- Arquivos que pode alterar:
  - `dados/normas/tabela_normas.json` — só os campos abaixo;
  - `docs/docs/pendencias_para_o_computador.md` e `docs/PLAN.md`.
- Arquivos que não pode tocar: `fabrica/`, `instrucoes/`, `config/`, `testes/`, `scripts/`, os demais arquivos de `dados/`, `AGENTS.md`, `docs/PLANO.md`, `docs/ARQUITETURA.md`.
- Teste de aceite (escrito antes do código): não há código. O gate continua verde, e `python -m fabrica preparar`, que valida `dados/` sem gastar nada, segue sem falha no gate (pelos testes que já o rodam).
- Critério de conclusão: as duas correções gravadas; nenhum `fonte` com "(a conferir na fonte)"; `data_conferencia` de 2026-11-28 nos 56; gate verde.
- Fora do escopo: acrescentar ou retirar dispositivos; mudar assunto, função ou tipos de um dispositivo.
- Depende de: 027.

**Regras deste brief**

- **Como foi a conferência:** os 56 textos foram comparados, no navegador do Mac do responsável, com as páginas oficiais do Planalto (Código de Processo Civil, Lei 13.105/2015; Código de Defesa do Consumidor, Lei 8.078/1990, compilado; Código Civil, Lei 10.406/2002, compilado; Lei 9.099/1995), sem o texto revogado (riscado). Diferenças só de grafia (ordinal "1o" e "1º", "no" e "nº", notas "Redação dada pela Lei…") não contam. Resultado: 54 conferem; 2 divergem.
- **Correções aprovadas pelo responsável em 2026-11-28:**
  1. `lei_9099_1995_art18`: "III - sempre que necessário, por oficial de justiça" passa a "III - sendo necessário, por oficial de justiça", como no texto oficial;
  2. `cdc_art18`: "com as indicações constantes do recipiente" passa a "com a indicações constantes do recipiente", literal do texto oficial, que traz o erro de concordância.
- **Em todos os 56 dispositivos:** `fonte` perde o sufixo " (a conferir na fonte)", e `data_conferencia` passa a "2026-11-28". O campo `versao` da tabela passa a "2026-11-28-conferida-1".
- **Pendências:** a linha da conferência dos 56 textos fica resolvida em 2026-11-28.
