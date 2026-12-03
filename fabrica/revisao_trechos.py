"""Revisão por trechos e pasta de aprovação (brief 035): `python -m fabrica revisao`.

- Pasta de aprovação: cada petição aprovada pela conferência do comando `base` é
  copiada, limpa, para `peticoes_para_aprovar/<rodada>/`, com um formulário de revisão
  ao lado (`<id>_revisao.md`, um bloco por trecho marcado) e um `LEIA-ME.md`.
- `revisao --aplicar`: lê os formulários. O trecho aprovado vira modelo (evento
  `aprovado_pelo_responsavel` no banco de exemplos); o reprovado sai do banco e o
  motivo do responsável vira uma correção, classificada pela IA (tarefa
  `classificar_correcao`): regra do programa, orientação ao redator ou pergunta ao
  conferente. As correções ficam em `saida/correcoes/correcoes.jsonl`, só acrescentado.
- Reconferência: logo depois, as regras do programa são aplicadas, sem API, a todas
  as petições aprovadas e a todos os exemplos ainda oferecidos; petição com o erro
  entra na lista "a refazer" (`saida/correcoes/a_refazer.jsonl`), que `base --refazer`
  consome e que só baixa quando a nova é aprovada (`saida/correcoes/refeitas.jsonl`).

Exceção declarada à regra de gravar só em `saida/`, como a importação do catálogo do
brief 033: a pasta `peticoes_para_aprovar/` fica fora de `saida/` e do git, e é
gravada aqui, num temporário e depois renomeada. Nela, só o `LEIA-ME.md` e o
`resultado_da_revisao.md` são refeitos; a petição só muda de lugar (para
`a_refazer/`) e o formulário preenchido nunca é sobrescrito.
"""

from __future__ import annotations

import datetime
import os
import re
import secrets
import unicodedata
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Literal

from pydantic import ValidationError

from fabrica import elementos
from fabrica.comum.api_claude import RESPOSTAS, ApiClaude
from fabrica.comum.arquivos import Arquivos
from fabrica.comum.formatos import (
    CatalogoElementos,
    Correcao,
    CorrecaoClassificada,
    EventoExemplo,
    ExemploElemento,
    FichaEscolha,
    MapaTipo,
    MapaTipos,
    PeticaoARefazer,
    PeticaoRefeita,
    Resposta,
)
from fabrica.conferencia.regras import MARCA
from fabrica.estado import Servicos

__all__ = [
    "ErroRevisao",
    "Parada",
    "aplicar",
    "a_refazer_abertas",
    "do_alcance",
    "ler_correcoes",
    "ler_formulario",
    "motivo_de_refazer",
    "orientacoes_em_markdown",
    "perguntas_do_alcance",
    "preparar",
    "registrar_refeita",
    "violacoes",
]

PASTA_APROVACAO = "peticoes_para_aprovar"
A_REFAZER = "a_refazer"
LEIA_ME = "LEIA-ME.md"
RESULTADO = "resultado_da_revisao.md"
PASTA_BASE = "saida/base"
PASTA_CORRECOES = "saida/correcoes"
CORRECOES = f"{PASTA_CORRECOES}/correcoes.jsonl"
LISTA_A_REFAZER = f"{PASTA_CORRECOES}/a_refazer.jsonl"
REFEITAS = f"{PASTA_CORRECOES}/refeitas.jsonl"
INSTRUCAO = "instrucoes/classificar_correcao.md"
TAREFA = "classificar_correcao"
APROVADOS_NO_PEDIDO = 5  # brief 035, seção 4: até 5 trechos aprovados do mesmo elemento
RODADA = re.compile(r"^b\d{2}$")
SEM_ELEMENTO = "Trecho sem elemento do catálogo"
ITEM = "correcao_{id}"  # nome do item da conferência de uma pergunta ao conferente

APROVO = frozenset({"aprovo", "a", "ok", "sim"})
REPROVO = frozenset({"reprovo", "r", "não", "nao"})
_DECISAO = "Decisão:"
_MOTIVO = "Motivo:"
_BLOCO = re.compile(r"^### Trecho (\d+) de (\d+) — .*<!-- trecho: (\S+) -->\s*$")

NOMES_DOS_TIPOS = {
    "regra_do_programa": "regra do programa",
    "orientacao_ao_redator": "orientação ao redator",
    "pergunta_ao_conferente": "pergunta ao conferente",
}

Decisao = Literal["aprovo", "reprovo"]


class ErroRevisao(Exception):
    """Pedido que não faz sentido: rodada fora do padrão, formulário com erro."""


class Parada(Exception):
    """A classificação pausou (API) ou o gasto cortou: o comando para, retomável."""

    def __init__(self, situacao: str) -> None:
        super().__init__(situacao)
        self.situacao = situacao


def _sem_marca(marcada: str) -> str:
    """O `<id>_marcada.md` sem a marca e a linha em branco do começo: a petição como veio."""
    prefixo = f"{MARCA}\n\n"
    return marcada[len(prefixo) :] if marcada.startswith(prefixo) else marcada


def _rodada(rodada: str) -> None:
    if not RODADA.match(rodada):
        raise ErroRevisao(f"rodada {rodada!r}: começa com b e tem dois dígitos (b01, b02...)")


# ---------------------------------------------------------------------------
# Correções: leitura, alcance e regras do programa
# ---------------------------------------------------------------------------


def ler_correcoes(arquivos: Arquivos) -> list[Correcao]:
    return arquivos.ler_linhas(CORRECOES, Correcao)


def _vale_para(correcao: Correcao, tipo: str, mapa_tipo: MapaTipo) -> bool:
    alcance = correcao.classificada.alcance
    if alcance == "todas":
        return True
    if alcance == "tipo_de_peca" or correcao.codigo == elementos.SEM_CODIGO:
        return correcao.tipo_peca == tipo
    return correcao.codigo in elementos.codigos_dos_blocos(mapa_tipo)


def do_alcance(
    correcoes: Iterable[Correcao], tipo: str, mapa_tipo: MapaTipo, tipo_correcao: str
) -> list[Correcao]:
    """As correções de um tipo que valem para os pedidos de um tipo de peça."""
    return [
        c
        for c in correcoes
        if c.classificada.tipo == tipo_correcao and _vale_para(c, tipo, mapa_tipo)
    ]


def orientacoes_em_markdown(orientacoes: Sequence[Correcao]) -> str:
    """O título `## Correções do revisor` da parte `estrutura` do pedido de redação."""
    if not orientacoes:
        return ""
    linhas = ["## Correções do revisor", ""]
    linhas += [f"- {c.id}: {c.classificada.texto}" for c in orientacoes]
    return "\n".join(linhas) + "\n"


def perguntas_do_alcance(
    correcoes: Iterable[Correcao], tipo: str, mapa_tipo: MapaTipo
) -> list[tuple[str, str]]:
    """(nome do item, pergunta) de cada pergunta ao conferente do alcance."""
    return [
        (ITEM.format(id=c.id), c.classificada.texto)
        for c in do_alcance(correcoes, tipo, mapa_tipo, "pergunta_ao_conferente")
    ]


def _primeira_linha(texto: str) -> str:
    return next((linha for linha in texto.splitlines() if linha.strip()), "")


def _contem(texto: str, formula: str) -> bool:
    return elementos.normalizar(formula) in elementos.normalizar(texto)


def _procurar(padrao: str, texto: str) -> str | None:
    try:
        achado = re.search(padrao, texto, re.IGNORECASE)
    except re.error:
        return None
    return achado.group(0) if achado else None


def violacoes(
    peticao_marcada: str, tipo: str, mapa_tipo: MapaTipo, correcoes: Iterable[Correcao]
) -> list[tuple[Correcao, str]]:
    """O que as regras do programa do alcance acham na petição: (correção, trecho achado).

    O padrão proibido procura no texto sem marcadores, ou só nas partes do elemento
    quando o alcance é `elemento`. A fórmula obrigatória de alcance `elemento` é
    conferida na primeira linha não vazia de cada parte daquele elemento; a de outro
    alcance, no texto inteiro.
    """
    partes = elementos.ler_marcadores(peticao_marcada)
    limpo = elementos.sem_marcadores(peticao_marcada)
    achadas: list[tuple[Correcao, str]] = []
    for c in do_alcance(correcoes, tipo, mapa_tipo, "regra_do_programa"):
        regra = c.classificada
        do_elemento = regra.alcance == "elemento"
        textos = [p.texto for p in partes if p.codigo == c.codigo] if do_elemento else [limpo]
        if regra.padrao_proibido:
            achado = next(
                (a for t in textos if (a := _procurar(regra.padrao_proibido, t)) is not None),
                None,
            )
            if achado is not None:
                achadas.append((c, achado))
        if regra.formula_obrigatoria:
            if do_elemento:
                for texto in textos:
                    if not _contem(_primeira_linha(texto), regra.formula_obrigatoria):
                        achadas.append((c, _primeira_linha(texto)))
                        break
            elif not _contem(limpo, regra.formula_obrigatoria):
                achadas.append((c, f"falta: {regra.formula_obrigatoria}"))
    return achadas


def _violacao_no_exemplo(c: Correcao, exemplo: ExemploElemento) -> str | None:
    """A regra no trecho do banco: o padrão no alcance; a fórmula só a de elemento."""
    regra = c.classificada
    if regra.tipo != "regra_do_programa":
        return None
    if regra.alcance == "elemento" and exemplo.codigo != c.codigo:
        return None
    if regra.alcance == "elemento" and c.codigo == elementos.SEM_CODIGO:
        if exemplo.tipo != c.tipo_peca:
            return None
    if regra.alcance == "tipo_de_peca" and exemplo.tipo != c.tipo_peca:
        return None
    if regra.padrao_proibido:
        achado = _procurar(regra.padrao_proibido, exemplo.texto)
        if achado is not None:
            return achado
    if regra.formula_obrigatoria and regra.alcance == "elemento":
        linha = _primeira_linha(exemplo.texto)
        if not _contem(linha, regra.formula_obrigatoria):
            return linha
    return None


def _insegura(
    regra: CorrecaoClassificada,
    reprovado: ExemploElemento,
    aprovados: Sequence[ExemploElemento],
) -> str:
    """Vazio se a regra do programa é segura; senão, por que não é (brief 035, seção 4)."""
    if regra.tipo != "regra_do_programa":
        return ""
    if bool(regra.padrao_proibido) == bool(regra.formula_obrigatoria):
        return "a regra precisa de um padrão proibido ou de uma fórmula obrigatória, só um"
    if regra.padrao_proibido:
        try:
            re.compile(regra.padrao_proibido, re.IGNORECASE)
        except re.error as erro:
            return f"o padrão não compila ({erro})"
        if _procurar(regra.padrao_proibido, reprovado.texto) is None:
            return "o padrão não acha o erro no trecho reprovado"
        for a in aprovados:
            if _procurar(regra.padrao_proibido, a.texto) is not None:
                return f"o padrão acha texto no trecho aprovado {a.id}"
        return ""
    # Fórmula: falta no reprovado e está nos aprovados do mesmo elemento.
    formula = regra.formula_obrigatoria

    def tem(exemplo: ExemploElemento) -> bool:
        alvo = exemplo.texto
        if regra.alcance == "elemento":
            alvo = _primeira_linha(alvo)
        return _contem(alvo, formula)

    if tem(reprovado):
        return "a fórmula já está no trecho reprovado"
    for a in aprovados:
        mesmo_tipo = regra.alcance != "tipo_de_peca" or a.tipo == reprovado.tipo
        if a.codigo == reprovado.codigo and mesmo_tipo and not tem(a):
            return f"falta a fórmula no trecho aprovado {a.id}"
    return ""


# ---------------------------------------------------------------------------
# Lista "a refazer"
# ---------------------------------------------------------------------------


def a_refazer_abertas(arquivos: Arquivos) -> dict[tuple[str, str], list[str]]:
    """(rodada, caso) → ids das correções violadas, das petições ainda não refeitas."""
    refeitas = {(r.rodada_origem, r.caso) for r in arquivos.ler_linhas(REFEITAS, PeticaoRefeita)}
    abertas: dict[tuple[str, str], list[str]] = {}
    for linha in arquivos.ler_linhas(LISTA_A_REFAZER, PeticaoARefazer):
        chave = (linha.rodada, linha.caso)
        if chave in refeitas:
            continue
        ids = abertas.setdefault(chave, [])
        ids += [i for i in linha.correcoes if i not in ids]
    return abertas


def registrar_refeita(
    arquivos: Arquivos,
    rodada_origem: str,
    caso: str,
    rodada_nova: str,
    quando: datetime.datetime,
) -> None:
    ja = any(
        (r.rodada_origem, r.caso) == (rodada_origem, caso)
        for r in arquivos.ler_linhas(REFEITAS, PeticaoRefeita)
    )
    if not ja:
        arquivos.acrescentar_linha(
            REFEITAS,
            PeticaoRefeita(
                rodada_origem=rodada_origem, caso=caso, rodada_nova=rodada_nova, quando=quando
            ),
        )


def motivo_de_refazer(ids: Sequence[str], correcoes: Sequence[Correcao]) -> str:
    """O `motivo` do pedido de redação da petição refeita: as correções violadas."""
    por_id = {c.id: c for c in correcoes}
    linhas = ["Correções do revisor que a versão anterior desta petição violou:"]
    for i in ids:
        c = por_id.get(i)
        if c is not None:
            tipo = NOMES_DOS_TIPOS[c.classificada.tipo]
            linhas.append(f"- {c.id} ({tipo}): {c.classificada.texto}")
    return "\n".join(linhas) + "\n"


# ---------------------------------------------------------------------------
# Formulário de revisão
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Bloco:
    numero: int
    total: int
    trecho: str  # id do exemplo no banco
    codigo: str
    texto: str


def blocos(marcada: str, rodada: str, caso: str, banco: elementos.Banco) -> list[Bloco]:
    """Os trechos da petição na ordem, cada um com o exemplo do banco que o guarda.

    O exemplo é o criado pela parte (`<código>_<rodada>_<caso>_<n>`) ou, se a parte
    usou um exemplo sem mudança, o próprio exemplo de base.
    """
    lidos: list[tuple[str, str, str]] = []
    for n, parte in enumerate(elementos.ler_marcadores(marcada), start=1):
        if parte.codigo is None:
            continue
        criado = f"{parte.codigo}_{rodada}_{caso}_{n}"
        if banco.exemplo(criado) is not None:
            lidos.append((criado, parte.codigo, parte.texto))
        elif parte.base is not None and banco.exemplo(parte.base) is not None:
            lidos.append((parte.base, parte.codigo, parte.texto))
    return [
        Bloco(numero=i, total=len(lidos), trecho=t, codigo=c, texto=x)
        for i, (t, c, x) in enumerate(lidos, start=1)
    ]


def _titulo_do_bloco(bloco: Bloco, catalogo: CatalogoElementos) -> str:
    if bloco.codigo == elementos.SEM_CODIGO:
        nome = SEM_ELEMENTO
    else:
        nomes = {e.codigo: e.nome for e in catalogo.elementos}
        nome = f"{nomes.get(bloco.codigo, bloco.codigo)} ({bloco.codigo})"
    return f"### Trecho {bloco.numero} de {bloco.total} — {nome} <!-- trecho: {bloco.trecho} -->"


def formulario(ficha: FichaEscolha, lista: Sequence[Bloco], catalogo: CatalogoElementos) -> str:
    linhas = [
        f"# Revisão de {ficha.id} — {ficha.rotulo}",
        "",
        "Em cada trecho, escreva na linha Decisão só aprovo ou reprovo. Ao reprovar, "
        "escreva o motivo na linha Motivo (pode usar várias linhas). Trecho com a linha "
        "Decisão vazia fica para depois.",
        "",
    ]
    for bloco in lista:
        linhas += [
            _titulo_do_bloco(bloco, catalogo),
            "",
            bloco.texto,
            "",
            f"{_DECISAO} ",
            f"{_MOTIVO} ",
            "",
        ]
    return "\n".join(linhas)


@dataclass(frozen=True)
class DecisaoLida:
    numero: int
    trecho: str
    decisao: Decisao | None  # None: ainda não revisado
    motivo: str


def ler_formulario(texto: str, nome: str) -> tuple[list[DecisaoLida], list[str]]:
    """As decisões do formulário e os erros, cada um com o trecho indicado."""
    lidas: list[DecisaoLida] = []
    erros: list[str] = []
    atual: tuple[int, str] | None = None
    linhas: list[str] = []

    def fechar() -> None:
        if atual is None:
            return
        numero, trecho = atual
        onde = next(
            (i for i in range(len(linhas) - 1, -1, -1) if linhas[i].startswith(_DECISAO)), None
        )
        if onde is None:
            erros.append(f"{nome}, trecho {numero}: falta a linha {_DECISAO}")
            return
        palavra = linhas[onde][len(_DECISAO) :].strip()
        motivo_linhas: list[str] = []
        no_motivo = False
        for linha in linhas[onde + 1 :]:
            if linha.startswith(_MOTIVO):
                no_motivo = True
                motivo_linhas.append(linha[len(_MOTIVO) :])
            elif no_motivo:
                motivo_linhas.append(linha)
        motivo = "\n".join(motivo_linhas).strip()
        chave = palavra.lower().rstrip(".!")
        decisao: Decisao | None
        if not chave:
            decisao = None
        elif chave in APROVO:
            decisao = "aprovo"
        elif chave in REPROVO:
            decisao = "reprovo"
        else:
            erros.append(f"{nome}, trecho {numero}: decisão {palavra!r} não é aprovo nem reprovo")
            return
        if decisao == "reprovo" and not motivo:
            erros.append(f"{nome}, trecho {numero}: reprovo sem motivo")
            return
        lidas.append(DecisaoLida(numero=numero, trecho=trecho, decisao=decisao, motivo=motivo))

    for linha in texto.splitlines():
        cabecalho = _BLOCO.match(linha)
        if cabecalho:
            fechar()
            atual, linhas = (int(cabecalho.group(1)), cabecalho.group(3)), []
        elif atual is not None:
            linhas.append(linha)
    fechar()
    return lidas, erros


# ---------------------------------------------------------------------------
# Pasta de aprovação (fora de `saida/`)
# ---------------------------------------------------------------------------


def _gravar(caminho: Path, texto: str, sobrescrever: bool = False) -> bool:
    """Grava num temporário e renomeia; sem `sobrescrever`, não toca no que existe."""
    if caminho.exists() and not sobrescrever:
        return False
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = caminho.with_name(f".{caminho.name}.tmp-{secrets.token_hex(6)}")
    with temporario.open("x", encoding="utf-8") as saida:
        saida.write(texto)
        saida.flush()
        os.fsync(saida.fileno())
    os.replace(temporario, caminho)
    return True


def _slug(texto: str) -> str:
    sem_acento = "".join(
        c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c)
    )
    return re.sub(r"[^a-z0-9]+", "_", sem_acento.lower()).strip("_")


def nome_da_peticao(ficha: FichaEscolha) -> str:
    return f"{ficha.id}_{ficha.tipo}_{_slug(ficha.materia)}.md"


def nome_do_formulario(caso: str) -> str:
    return f"{caso}_revisao.md"


def pasta_de_aprovacao(arquivos: Arquivos, rodada: str) -> Path:
    return arquivos.raiz / PASTA_APROVACAO / rodada


def _aprovadas(arquivos: Arquivos, rodada: str) -> list[FichaEscolha]:
    pasta = f"{PASTA_BASE}/{rodada}/aprovadas"
    return [
        arquivos.ler_json(c, FichaEscolha) for c in arquivos.listar(pasta, "*_ficha_escolha.json")
    ]


def _mover_para_refazer(pasta: Path, nome: str) -> None:
    origem = pasta / nome
    destino = pasta / A_REFAZER / nome
    if origem.exists() and not destino.exists():
        destino.parent.mkdir(parents=True, exist_ok=True)
        os.replace(origem, destino)


@dataclass(frozen=True)
class Preparo:
    pasta: Path
    peticoes: int
    formularios_novos: int


def preparar(rodada: str, servicos: Servicos) -> Preparo:
    """Grava a pasta de aprovação da rodada a partir de `saida/base/<rodada>/aprovadas/`.

    Não chama a API; o formulário que já existe não é sobrescrito.
    """
    _rodada(rodada)
    arquivos = servicos.arquivos
    fichas = _aprovadas(arquivos, rodada)
    if not fichas:
        raise ErroRevisao(f"a rodada {rodada} não tem petição aprovada")
    pasta = pasta_de_aprovacao(arquivos, rodada)
    banco = elementos.Banco(arquivos)
    catalogo = elementos.ler_catalogo_gravado(arquivos)
    abertas = a_refazer_abertas(arquivos)
    novos = 0
    for ficha in fichas:
        aprovadas = f"{PASTA_BASE}/{rodada}/aprovadas"
        nome = nome_da_peticao(ficha)
        if (rodada, ficha.id) in abertas:
            _mover_para_refazer(pasta, nome)
            if not (pasta / A_REFAZER / nome).exists():
                _gravar(pasta / A_REFAZER / nome, arquivos.ler_texto(f"{aprovadas}/{ficha.id}.md"))
        elif not (pasta / A_REFAZER / nome).exists():
            _gravar(pasta / nome, arquivos.ler_texto(f"{aprovadas}/{ficha.id}.md"))
        marcada = _sem_marca(arquivos.ler_texto(f"{aprovadas}/{ficha.id}_marcada.md"))
        lista = blocos(marcada, rodada, ficha.id, banco)
        if _gravar(pasta / nome_do_formulario(ficha.id), formulario(ficha, lista, catalogo)):
            novos += 1
    _leia_me(rodada, fichas, pasta, abertas)
    return Preparo(pasta=pasta, peticoes=len(fichas), formularios_novos=novos)


def _revisados(pasta: Path, caso: str) -> tuple[int, int]:
    caminho = pasta / nome_do_formulario(caso)
    if not caminho.exists():
        return 0, 0
    texto = caminho.read_text(encoding="utf-8")
    total = sum(bool(_BLOCO.match(linha)) for linha in texto.splitlines())
    lidas, _ = ler_formulario(texto, caminho.name)
    return sum(d.decisao is not None for d in lidas), total


def _leia_me(
    rodada: str,
    fichas: Sequence[FichaEscolha],
    pasta: Path,
    abertas: dict[tuple[str, str], list[str]],
) -> None:
    linhas = [f"# Petições para aprovar — rodada {rodada}", "", "## Petições", ""]
    a_refazer: list[str] = []
    for ficha in fichas:
        nome = nome_da_peticao(ficha)
        feitos, total = _revisados(pasta, ficha.id)
        if (rodada, ficha.id) in abertas:
            arquivo = f"{A_REFAZER}/{nome}"
            a_refazer.append(f"- `{arquivo}`: viola {', '.join(abertas[(rodada, ficha.id)])}")
        else:
            arquivo = nome
        linhas.append(
            f"- `{arquivo}` — tipo: {ficha.rotulo}; matéria: {ficha.materia}; "
            f"tese: {ficha.tese}; trechos revisados: {feitos} de {total}"
        )
    linhas += ["", "## A refazer", "", *(a_refazer or ["- nenhuma"]), ""]
    linhas += [
        "## Como revisar",
        "",
        "1. Leia a petição. No arquivo `<id>_revisao.md` dela, escreva `aprovo` ou "
        "`reprovo` na linha Decisão de cada trecho; ao reprovar, escreva o motivo na linha "
        "Motivo. Pode revisar só alguns trechos e continuar depois.",
        "2. No Terminal, na pasta `~/github/pet_sint`, rode:",
        "",
        f"   uv run python -m fabrica revisao --aplicar --rodada {rodada}",
        "",
        "   O trecho aprovado vira modelo para os trechos parecidos das outras petições. "
        "O reprovado vira uma correção que vale para todas as petições; a IA decide o "
        "tipo dela, e isso custa centavos por trecho reprovado.",
        f"3. Leia `{RESULTADO}`: as correções criadas e as petições que precisam ser refeitas.",
        "4. Para refazer essas petições, numa rodada nova (por exemplo b02):",
        "",
        "   uv run python -m fabrica base --rodada b02 --refazer",
        "",
    ]
    _gravar(pasta / LEIA_ME, "\n".join(linhas), sobrescrever=True)


# ---------------------------------------------------------------------------
# Aplicar a revisão
# ---------------------------------------------------------------------------


@dataclass
class ResultadoRevisao:
    aprovados: list[tuple[str, int, str]] = field(default_factory=list)  # caso, nº, trecho
    reprovados: list[tuple[str, int, str, str]] = field(default_factory=list)  # + motivo
    correcoes: list[Correcao] = field(default_factory=list)
    a_refazer: dict[tuple[str, str], list[str]] = field(default_factory=dict)
    exemplos_retirados: list[tuple[str, str]] = field(default_factory=list)  # exemplo, correção
    arquivo: Path | None = None


def _ja_decididos(banco: elementos.Banco) -> set[tuple[str, str, str]]:
    return {
        (e.exemplo, e.rodada, e.caso)
        for e in banco.eventos()
        if e.evento in ("aprovado_pelo_responsavel", "reprovado_pelo_responsavel")
    }


def _decisoes_novas(
    pasta: Path, rodada: str, banco: elementos.Banco
) -> list[tuple[str, DecisaoLida]]:
    formularios = sorted(pasta.glob("B[0-9][0-9]_revisao.md"))
    if not formularios:
        raise ErroRevisao(
            f"{PASTA_APROVACAO}/{rodada}/ não tem formulário de revisão: "
            f"rode antes `revisao --preparar --rodada {rodada}`"
        )
    erros: list[str] = []
    lidas: list[tuple[str, DecisaoLida]] = []
    for caminho in formularios:
        caso = caminho.name.split("_", 1)[0]
        decisoes, achados = ler_formulario(caminho.read_text(encoding="utf-8"), caminho.name)
        erros += achados
        lidas += [(caso, d) for d in decisoes if d.decisao is not None]
    if erros:
        raise ErroRevisao("formulário com erro, nada foi aplicado:\n" + "\n".join(erros))
    feitos = _ja_decididos(banco)
    return [(caso, d) for caso, d in lidas if (d.trecho, rodada, caso) not in feitos]


def _evento(
    banco: elementos.Banco,
    exemplo: str,
    evento: str,
    rodada: str,
    caso: str,
    servicos: Servicos,
    motivo: str = "",
    item: str | None = None,
) -> None:
    banco.registrar(
        EventoExemplo.model_validate(
            {
                "exemplo": exemplo,
                "evento": evento,
                "rodada": rodada,
                "caso": caso,
                "versao": None,
                "motivo": motivo,
                "novo_exemplo": None,
                "item": item,
                "quando": servicos.relogio(),
            }
        )
    )


def _aprovados_pelo_responsavel(banco: elementos.Banco) -> list[ExemploElemento]:
    historicos = banco.historicos()
    return [
        e
        for e in banco.exemplos()
        if (h := historicos.get(e.id)) is not None and h.aprovado and not h.reprovado
    ]


def _conteudo_da_classificacao(
    reprovado: ExemploElemento, motivo: str, aprovados: Sequence[ExemploElemento]
) -> str:
    mesmos = sorted((a for a in aprovados if a.codigo == reprovado.codigo), key=lambda a: a.id)[
        :APROVADOS_NO_PEDIDO
    ]
    linhas = ["## Trecho reprovado", "", reprovado.texto, "", "## Motivo do revisor", "", motivo]
    linhas += ["", "## Trechos do mesmo elemento aprovados pelo revisor", ""]
    if not mesmos:
        linhas.append("(nenhum)")
    for a in mesmos:
        linhas += [f"### {a.id}", "", a.texto, ""]
    return "\n".join(linhas) + "\n"


def _classificar(
    api: ApiClaude,
    arquivos: Arquivos,
    rodada: str,
    caso: str,
    reprovado: ExemploElemento,
    motivo: str,
    ficha: FichaEscolha,
    aprovados: Sequence[ExemploElemento],
) -> tuple[CorrecaoClassificada | None, str]:
    """A classificação da IA, ou None e o porquê (recusa, fora do formato depois do t2)."""
    catalogo = elementos.ler_catalogo_gravado(arquivos)
    partes = {
        "instrucoes": arquivos.ler_texto(INSTRUCAO),
        "estrutura": elementos.ficha_do_elemento(reprovado.codigo, catalogo),
        "ficha": f"tipo: {ficha.rotulo}\nmatéria: {ficha.materia}\ntese: {ficha.tese}\n",
        "conteudo": _conteudo_da_classificacao(reprovado, motivo, aprovados),
    }
    peca = f"{rodada}_{caso}_{reprovado.id}"
    caminho = api.gravar_pedido(rodada, peca, None, TAREFA, partes, CorrecaoClassificada)
    for tentativa in (1, 2):
        situacao = api.coletar(caminho)
        if situacao in ("pausa", "corte"):
            raise Parada(situacao)
        if situacao == "recusa":
            return None, "a IA recusou a classificação"
        if situacao == "ok":
            nome = PurePosixPath(caminho).stem
            conteudo = arquivos.ler_json(f"{RESPOSTAS}/{nome}.json", Resposta).conteudo
            try:
                return CorrecaoClassificada.model_validate_json(conteudo), ""
            except ValidationError:
                pass
        if tentativa == 1:
            caminho = api.gravar_pedido_igual(caminho)
    return None, "a resposta da IA veio fora do formato duas vezes"


def _ficha(arquivos: Arquivos, rodada: str, caso: str) -> FichaEscolha:
    return arquivos.ler_json(
        f"{PASTA_BASE}/{rodada}/aprovadas/{caso}_ficha_escolha.json", FichaEscolha
    )


def _criar_correcao(
    rodada: str,
    caso: str,
    reprovado: ExemploElemento,
    motivo: str,
    servicos: Servicos,
    aprovados: Sequence[ExemploElemento],
) -> Correcao:
    arquivos = servicos.arquivos
    existentes = ler_correcoes(arquivos)
    ja = next(
        (c for c in existentes if (c.rodada, c.caso, c.trecho) == (rodada, caso, reprovado.id)),
        None,
    )
    if ja is not None:  # retomada: a correção foi gravada antes da interrupção
        return ja
    if servicos.api_claude is None:
        raise ErroRevisao("há trecho reprovado e falta a chave da API (variável ANTHROPIC_API_KEY)")
    ficha = _ficha(arquivos, rodada, caso)
    classificada, rebaixada = _classificar(
        servicos.api_claude, arquivos, rodada, caso, reprovado, motivo, ficha, aprovados
    )
    if classificada is None:
        classificada = CorrecaoClassificada(
            tipo="orientacao_ao_redator",
            alcance="elemento",
            texto=motivo,
            padrao_proibido="",
            formula_obrigatoria="",
            justificativa=rebaixada,
        )
    else:
        porque = _insegura(classificada, reprovado, aprovados)
        if porque:
            rebaixada = f"regra do programa insegura: {porque}"
            classificada = classificada.model_copy(
                update={
                    "tipo": "orientacao_ao_redator",
                    "padrao_proibido": "",
                    "formula_obrigatoria": "",
                }
            )
    correcao = Correcao(
        id=f"K{len(existentes) + 1:04d}",
        data=servicos.relogio().date(),
        rodada=rodada,
        trecho=reprovado.id,
        caso=caso,
        tipo_peca=reprovado.tipo,
        codigo=reprovado.codigo,
        motivo=motivo,
        classificada=classificada,
        rebaixada=rebaixada,
    )
    arquivos.acrescentar_linha(CORRECOES, correcao)
    return correcao


def _reconferir(rodada: str, servicos: Servicos, resultado: ResultadoRevisao) -> set[str]:
    """As regras do programa sobre as aprovadas e os exemplos oferecidos, sem API.

    Devolve as rodadas cuja pasta de aprovação mudou.
    """
    arquivos = servicos.arquivos
    regras = [c for c in ler_correcoes(arquivos) if c.classificada.tipo == "regra_do_programa"]
    if not regras:
        return set()
    mapa: MapaTipos = elementos.ler_mapa(arquivos)
    abertas = a_refazer_abertas(arquivos)
    refeitas = {(r.rodada_origem, r.caso) for r in arquivos.ler_linhas(REFEITAS, PeticaoRefeita)}
    mudadas: set[str] = set()
    for caminho in arquivos.listar(PASTA_BASE, "*/aprovadas/*_ficha_escolha.json"):
        ficha = arquivos.ler_json(caminho, FichaEscolha)
        da_rodada = PurePosixPath(caminho).parts[2]
        chave = (da_rodada, ficha.id)
        if chave in refeitas:
            continue
        marcada = _sem_marca(
            arquivos.ler_texto(f"{PASTA_BASE}/{da_rodada}/aprovadas/{ficha.id}_marcada.md")
        )
        achadas = violacoes(marcada, ficha.tipo, elementos.mapa_do_tipo(mapa, ficha.tipo), regras)
        novas = [c.id for c, _ in achadas if c.id not in abertas.get(chave, [])]
        novas = list(dict.fromkeys(novas))
        if novas:
            arquivos.acrescentar_linha(
                LISTA_A_REFAZER,
                PeticaoARefazer(
                    rodada=da_rodada, caso=ficha.id, correcoes=novas, quando=servicos.relogio()
                ),
            )
            abertas.setdefault(chave, []).extend(novas)
        if chave in abertas:
            pasta = pasta_de_aprovacao(arquivos, da_rodada)
            if (pasta / nome_da_peticao(ficha)).exists():
                _mover_para_refazer(pasta, nome_da_peticao(ficha))
                mudadas.add(da_rodada)
    banco = elementos.Banco(arquivos)
    historicos = banco.historicos()
    for exemplo in banco.exemplos():
        h = historicos.get(exemplo.id)
        if h is not None and not h.oferecido:
            continue
        for c in regras:
            achado = _violacao_no_exemplo(c, exemplo)
            if achado is not None:
                _evento(
                    banco,
                    exemplo.id,
                    "erro_apontado",
                    rodada,
                    exemplo.caso,
                    servicos,
                    motivo=f"{c.classificada.texto} (achado: {achado})",
                    item=c.id,
                )
                resultado.exemplos_retirados.append((exemplo.id, c.id))
                break
    return mudadas


def aplicar(
    rodada: str, servicos: Servicos, avisar: Callable[[str], None] = lambda linha: None
) -> ResultadoRevisao:
    """Aplica as decisões novas dos formulários da rodada (brief 035, seção 3)."""
    _rodada(rodada)
    arquivos = servicos.arquivos
    pasta = pasta_de_aprovacao(arquivos, rodada)
    banco = elementos.Banco(arquivos)
    novas = _decisoes_novas(pasta, rodada, banco)
    resultado = ResultadoRevisao()
    # Primeiro as aprovações: o trecho aprovado agora já protege contra regra insegura.
    for caso, d in novas:
        if d.decisao == "aprovo":
            _evento(banco, d.trecho, "aprovado_pelo_responsavel", rodada, caso, servicos)
            resultado.aprovados.append((caso, d.numero, d.trecho))
    for caso, d in novas:
        if d.decisao != "reprovo":
            continue
        reprovado = banco.exemplo(d.trecho)
        if reprovado is None:
            raise ErroRevisao(f"{caso}, trecho {d.numero}: {d.trecho} não está no banco")
        aprovados = _aprovados_pelo_responsavel(banco)
        correcao = _criar_correcao(rodada, caso, reprovado, d.motivo, servicos, aprovados)
        _evento(
            banco,
            d.trecho,
            "reprovado_pelo_responsavel",
            rodada,
            caso,
            servicos,
            motivo=d.motivo,
            item=correcao.id,
        )
        resultado.reprovados.append((caso, d.numero, d.trecho, d.motivo))
        resultado.correcoes.append(correcao)
        avisar(f"{caso}, trecho {d.numero}: correção {correcao.id} ({correcao.classificada.tipo})")
    mudadas = _reconferir(rodada, servicos, resultado) | {rodada}
    abertas = a_refazer_abertas(arquivos)
    resultado.a_refazer = abertas
    for outra in sorted(mudadas):
        fichas = _aprovadas(arquivos, outra)
        pasta_outra = pasta_de_aprovacao(arquivos, outra)
        if fichas and pasta_outra.is_dir():
            _leia_me(outra, fichas, pasta_outra, abertas)
    resultado.arquivo = pasta / RESULTADO
    _gravar(resultado.arquivo, _resultado_markdown(rodada, resultado), sobrescrever=True)
    return resultado


def _resultado_markdown(rodada: str, r: ResultadoRevisao) -> str:
    linhas = [f"# Resultado da revisão — rodada {rodada}", "", "## Trechos aprovados", ""]
    linhas += [
        f"- {caso}, trecho {n} (`{t}`): vira modelo para os trechos parecidos"
        for caso, n, t in r.aprovados
    ] or ["- nenhum novo"]
    linhas += ["", "## Trechos reprovados", ""]
    linhas += [
        f"- {caso}, trecho {n} (`{t}`): {motivo}" for caso, n, t, motivo in r.reprovados
    ] or ["- nenhum novo"]
    linhas += ["", "## Correções criadas", ""]
    for c in r.correcoes:
        k = c.classificada
        linhas.append(
            f"- {c.id} — {NOMES_DOS_TIPOS[k.tipo]}, alcance {k.alcance} "
            f"(trecho `{c.trecho}`): {k.texto}"
        )
        if k.padrao_proibido:
            linhas.append(f"  - padrão proibido: `{k.padrao_proibido}`")
        if k.formula_obrigatoria:
            linhas.append(f'  - fórmula obrigatória: "{k.formula_obrigatoria}"')
        if c.rebaixada:
            linhas.append(f"  - virou orientação ao redator: {c.rebaixada}")
    if not r.correcoes:
        linhas.append("- nenhuma nova")
    linhas += ["", "## Petições que precisam ser refeitas", ""]
    linhas += [
        f"- rodada {rodada_}, {caso}: viola {', '.join(ids)}"
        for (rodada_, caso), ids in sorted(r.a_refazer.items())
    ] or ["- nenhuma"]
    linhas += ["", "## Exemplos do banco retirados pelas regras do programa", ""]
    linhas += [f"- `{e}`: {c}" for e, c in r.exemplos_retirados] or ["- nenhum"]
    linhas += [
        "",
        "Para refazer as petições da lista, numa rodada nova (por exemplo b02):",
        "",
        "    uv run python -m fabrica base --rodada b02 --refazer",
        "",
    ]
    return "\n".join(linhas)
