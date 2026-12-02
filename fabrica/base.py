"""Base de petições-modelo, fora da esteira (brief 032): `python -m fabrica base`.

Para cada caso de `dados/base/casos_base.json`: o Opus escreve a petição-modelo
(tarefa `base_redacao`); o programa procura dado de identificação fora de campo
padrão, citação fora da tabela e termo de lei revogada; o Opus, numa chamada
separada, confere (tarefa `base_conferencia`). A versão reprovada é refeita uma
vez, com o motivo; reprovada de novo, o caso é descartado. A aprovada é gravada
com a marca na primeira linha e com a ficha de escolha.

Exceção declarada à ARQUITETURA §7, só para este comando: este módulo chama
`gravar_pedido`, `gravar_pedido_igual` e `coletar` diretamente, fora do `estado.py`.
Tudo vai para `saida/base/<rodada>/`, nada é sobrescrito, e o comando é retomável:
o caso com desfecho gravado não é pedido de novo.
"""

from __future__ import annotations

import random
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import PurePosixPath

from pydantic import BaseModel, ValidationError

from fabrica import estruturas
from fabrica.comum.api_claude import RESPOSTAS, ApiClaude
from fabrica.comum.arquivos import Arquivos
from fabrica.comum.formatos import (
    Acrescimo,
    CamposPadrao,
    CasoBase,
    CasosBase,
    CatalogoTipos,
    DesfechoBase,
    Divergencia,
    Familia,
    FichaEscolha,
    ItemConferenciaBase,
    Perfil,
    Resposta,
    RespostaBase,
    RespostaConferenciaBase,
    ResultadoProgramaBase,
    TabelaNormas,
    TermosInequivocos,
)
from fabrica.conferencia import citacoes, regras
from fabrica.estado import Servicos

__all__ = ["DesfechoBase", "ErroBase", "Execucao", "campos_fora", "itens_da_conferencia", "rodar"]

PASTA = "saida/base"
CASOS = "dados/base/casos_base.json"
CAMPOS = "dados/base/campos_padrao.json"
CATALOGO = "dados/catalogo/tipos.json"
TABELA = "dados/normas/tabela_normas.json"
TERMOS = "dados/conferencia/termos_inequivocos.json"
INSTRUCAO_REDACAO = "instrucoes/base_redacao.md"
INSTRUCAO_CONFERENCIA = "instrucoes/base_conferencia.md"
TAREFA_REDACAO = "base_redacao"
TAREFA_CONFERENCIA = "base_conferencia"
MARCA = regras.MARCA
RODADA = re.compile(r"^b\d{2}$")
VERSOES = 2  # brief 032, decisão 3: refeita uma vez
SEMENTE_DO_SORTEIO = 32  # brief 032: leitura opcional do responsável
LIDOS_NO_SORTEIO = 5
MILIONESIMOS_POR_DOLAR = 100 * 1_000_000  # custo em milionésimos de centavo

ITENS: tuple[ItemConferenciaBase, ...] = (
    "cabimento",
    "competencia_enderecamento",
    "prazo_e_momento",
    "legitimidade",
    "pedidos",
    "fundamento",
    "coerencia",
    "pecas_anteriores",
    "argumentacao_suficiente",
    "texto_generico",
    "campos_padrao",
    "tese_serve_aos_fatos",
    "descricao_de_uso",
)

# Dado de identificação procurado fora de colchetes (brief 032, passo 2).
_MESES = (
    "janeiro|fevereiro|março|marco|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro"
)
PADROES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("CPF", re.compile(r"(?<!\d)\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?!\d)")),
    ("CNPJ", re.compile(r"(?<!\d)\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}(?!\d)")),
    (
        "número de processo",
        re.compile(r"(?<!\d)\d{7}-?\d{2}\.?\d{4}\.?\d\.?\d{2}\.?\d{4}(?!\d)"),
    ),
    ("CEP", re.compile(r"(?<!\d)\d{5}-\d{3}(?!\d)")),
    ("telefone", re.compile(r"(?<![\d.,])\(?\d{2}\)?\s?9?\d{4}-?\d{4}(?![\d.,])")),
    ("e-mail", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")),
    ("OAB", re.compile(r"\bOAB\b[^\d\n]{0,12}\d")),
    ("data", re.compile(r"(?<![\d.])\d{1,2}/\d{1,2}/\d{2,4}(?![\d/])")),
    (
        "data por extenso",
        re.compile(rf"\b\d{{1,2}}º?\s+de\s+(?:{_MESES})\s+de\s+\d{{4}}\b", re.IGNORECASE),
    ),
)
_COLCHETES = re.compile(r"\[[^\[\]\n]*\]")


class ErroBase(Exception):
    """Pedido do comando que não faz sentido: rodada fora do padrão, caso desconhecido."""


@dataclass
class Execucao:
    desfechos: dict[str, DesfechoBase] = field(default_factory=dict)
    parada: str | None = None  # "pausa" ou "corte": o comando para e retoma depois
    relatorio: str | None = None


@dataclass(frozen=True)
class _Contexto:
    rodada: str
    servicos: Servicos
    api: ApiClaude
    tabela: TabelaNormas
    termos: TermosInequivocos
    campos: CamposPadrao
    catalogo: CatalogoTipos

    @property
    def pasta(self) -> str:
        return f"{PASTA}/{self.rodada}"


class _Parada(Exception):
    """A coleta pausou (API) ou o gasto cortou: o comando para, retomável."""

    def __init__(self, situacao: str) -> None:
        super().__init__(situacao)
        self.situacao = situacao


@dataclass(frozen=True)
class _Descarte:
    causa: str
    motivo: str


# ---------------------------------------------------------------------------
# Leitura dos dados
# ---------------------------------------------------------------------------


def ler_casos(arquivos: Arquivos) -> list[CasoBase]:
    return arquivos.ler_json(CASOS, CasosBase).casos


def ler_campos(arquivos: Arquivos) -> CamposPadrao:
    return arquivos.ler_json(CAMPOS, CamposPadrao)


# ---------------------------------------------------------------------------
# Programa
# ---------------------------------------------------------------------------


def campos_fora(texto: str) -> list[Divergencia]:
    """Cada dado de identificação achado fora de colchetes é uma divergência."""
    sem_campos = _COLCHETES.sub(" ", texto)
    achados: list[Divergencia] = []
    for nome, padrao in PADROES:
        for achado in padrao.finditer(sem_campos):
            achados.append(
                Divergencia(
                    regra=f"campo padrão: {nome}",
                    extraido=achado.group(0),
                    ficha="dado de identificação fora de campo padrão",
                )
            )
    return achados


def _programa(peticao: str, ctx: _Contexto) -> ResultadoProgramaBase:
    divergencias = campos_fora(peticao)
    conferidas = citacoes.conferir(peticao, ctx.tabela)
    if conferidas.item.resposta == "nao_passa":
        divergencias += conferidas.item.divergencias
    termos = regras.termos_inequivocos(peticao, ctx.termos)
    if termos.resposta == "nao_passa":
        divergencias += termos.divergencias
    return ResultadoProgramaBase(divergencias=divergencias, perguntas=list(conferidas.perguntas))


# ---------------------------------------------------------------------------
# Partes dos pedidos
# ---------------------------------------------------------------------------


def itens_da_conferencia(caso: CasoBase) -> list[ItemConferenciaBase]:
    """Os itens que se aplicam: `pecas_anteriores` só com peça anterior."""
    return [i for i in ITENS if i != "pecas_anteriores" or caso.peca_anterior is not None]


def _estrutura_markdown(caso: CasoBase, ctx: _Contexto) -> str:
    tipo = next(t for t in ctx.catalogo.tipos if t.nome_curto == caso.tipo)
    arquivos = ctx.servicos.arquivos
    familia = arquivos.ler_json(f"dados/estruturas/familias/{tipo.familia}.json", Familia)
    perfil = arquivos.ler_json(f"dados/estruturas/perfis/{tipo.perfil}.json", Perfil)
    rel_acrescimo = f"dados/estruturas/acrescimos/{caso.tipo}.json"
    acrescimo = (
        arquivos.ler_json(rel_acrescimo, Acrescimo) if arquivos.existe(rel_acrescimo) else None
    )
    return estruturas.em_markdown(estruturas.montar(caso.tipo, familia, perfil, acrescimo))


def _lista_de_campos(campos: CamposPadrao) -> str:
    linhas = ["# Campos padrão", ""]
    linhas += [f"- {c}" for c in campos.campos]
    linhas += ["", "Campos de prefixo livre:", ""]
    linhas += [f"- {p}" for p in campos.prefixo_livre]
    return "\n".join(linhas) + "\n"


def _trecho(caso: CasoBase, ctx: _Contexto) -> str:
    geral = ctx.servicos.config.geral
    return estruturas.trecho_da_tabela(
        ctx.tabela,
        caso.tipo,
        geral.trecho.teto_tokens,
        geral.modelo_local.divisor_caracteres_por_token,
    ).texto


def _ficha(caso: CasoBase) -> str:
    return caso.model_dump_json(indent=2)


def _estrutura_conferencia(caso: CasoBase, perguntas: Sequence[str]) -> str:
    linhas = ["# Itens", ""]
    linhas += [f"- {i}" for i in itens_da_conferencia(caso)]
    linhas += ["", "# Perguntas de citação", ""]
    linhas += [f"- {p}" for p in perguntas] or ["(nenhuma)"]
    return "\n".join(linhas) + "\n"


# ---------------------------------------------------------------------------
# Coleta com a regra da resposta fora do formato
# ---------------------------------------------------------------------------


def _conteudo(ctx: _Contexto, caminho_pedido: str) -> str:
    nome = PurePosixPath(caminho_pedido).stem
    resposta = ctx.servicos.arquivos.ler_json(f"{RESPOSTAS}/{nome}.json", Resposta)
    return resposta.conteudo


def _pedir[M: BaseModel](
    ctx: _Contexto,
    caminho_t1: str,
    modelo: type[M],
    aceita: Callable[[M], bool],
) -> M | _Descarte:
    """t1 e, se fora do formato, um t2 igual; recusa descarta na hora (brief 030)."""
    caminho = caminho_t1
    for tentativa in (1, 2):
        situacao = ctx.api.coletar(caminho)
        if situacao in ("pausa", "corte"):
            raise _Parada(situacao)
        if situacao == "recusa":
            return _Descarte("recusa", f"{PurePosixPath(caminho).stem}: recusa da API")
        if situacao == "ok":
            try:
                lida = modelo.model_validate_json(_conteudo(ctx, caminho))
            except ValidationError:
                lida = None
            if lida is not None and aceita(lida):
                return lida
        if tentativa == 1:
            caminho = ctx.api.gravar_pedido_igual(caminho)
    return _Descarte("formato", f"{PurePosixPath(caminho).stem}: resposta fora do formato")


# ---------------------------------------------------------------------------
# Um caso
# ---------------------------------------------------------------------------


def _completa(caso: CasoBase, perguntas: int) -> Callable[[RespostaConferenciaBase], bool]:
    """Exatamente os itens pedidos e uma resposta por pergunta de citação."""
    pedidos = sorted(itens_da_conferencia(caso))

    def completa(resposta: RespostaConferenciaBase) -> bool:
        itens = sorted(i.item for i in resposta.itens)
        return itens == pedidos and len(resposta.citacoes) == perguntas

    return completa


def _motivo(programa: ResultadoProgramaBase, conferida: RespostaConferenciaBase) -> str:
    linhas = [f"- programa, {d.regra}: {d.extraido} ({d.ficha})" for d in programa.divergencias]
    linhas += [
        f"- conferência, item {i.item}: {i.trecho}"
        for i in conferida.itens
        if i.resposta == "nao_passa"
    ]
    linhas += [
        f"- conferência, citação: {c.pergunta}: {c.trecho}"
        for c in conferida.citacoes
        if c.resposta == "nao_passa"
    ]
    return "\n".join(linhas) + "\n"


def _caso(caso: CasoBase, ctx: _Contexto) -> DesfechoBase:
    arquivos = ctx.servicos.arquivos
    peca = f"{ctx.rodada}_{caso.id}"
    instrucao = arquivos.ler_texto(INSTRUCAO_REDACAO)
    estrutura = _estrutura_markdown(caso, ctx) + "\n" + _lista_de_campos(ctx.campos)
    trecho = _trecho(caso, ctx)
    ficha = _ficha(caso)
    motivo: str | None = None
    for versao in range(1, VERSOES + 1):
        partes = {"instrucoes": instrucao, "estrutura": estrutura, "trecho": trecho, "ficha": ficha}
        if motivo is not None:
            partes["motivo"] = motivo
        pedido = ctx.api.gravar_pedido(
            ctx.rodada, peca, versao, TAREFA_REDACAO, partes, RespostaBase
        )
        redigida = _pedir(ctx, pedido, RespostaBase, lambda r: True)
        if isinstance(redigida, _Descarte):
            return _descarte(caso, versao, redigida)

        caminho_programa = f"{ctx.pasta}/{caso.id}_v{versao}_programa.json"
        if arquivos.existe(caminho_programa):
            programa = arquivos.ler_json(caminho_programa, ResultadoProgramaBase)
        else:
            programa = _programa(redigida.peticao, ctx)
            arquivos.gravar_json(caminho_programa, programa)

        pedido = ctx.api.gravar_pedido(
            ctx.rodada,
            peca,
            versao,
            TAREFA_CONFERENCIA,
            {
                "instrucoes": arquivos.ler_texto(INSTRUCAO_CONFERENCIA),
                "estrutura": _estrutura_conferencia(caso, programa.perguntas),
                "trecho": trecho,
                "ficha": ficha,
                "conteudo": redigida.model_dump_json(indent=2),
            },
            RespostaConferenciaBase,
        )
        conferida = _pedir(
            ctx, pedido, RespostaConferenciaBase, _completa(caso, len(programa.perguntas))
        )
        if isinstance(conferida, _Descarte):
            return _descarte(caso, versao, conferida)

        aprovada = (
            not programa.divergencias
            and all(i.resposta == "passa" for i in conferida.itens)
            and all(c.resposta == "passa" for c in conferida.citacoes)
        )
        if aprovada:
            _gravar_aprovada(caso, versao, redigida, ctx)
            return DesfechoBase(
                id=caso.id, situacao="aprovada", versao=versao, causa=None, motivo=None
            )
        motivo = _motivo(programa, conferida)
    return _descarte(caso, VERSOES, _Descarte("conteúdo", motivo or ""))


def _descarte(caso: CasoBase, versao: int, descarte: _Descarte) -> DesfechoBase:
    return DesfechoBase(
        id=caso.id,
        situacao="descartada",
        versao=versao,
        causa=descarte.causa,  # type: ignore[arg-type]
        motivo=descarte.motivo,
    )


def _gravar_aprovada(caso: CasoBase, versao: int, redigida: RespostaBase, ctx: _Contexto) -> None:
    arquivos = ctx.servicos.arquivos
    pasta = f"{ctx.pasta}/aprovadas"
    caminho = f"{pasta}/{caso.id}.md"
    if not arquivos.existe(caminho):
        arquivos.gravar_texto(caminho, f"{MARCA}\n\n{redigida.peticao}")
    caminho_ficha = f"{pasta}/{caso.id}_ficha_escolha.json"
    if not arquivos.existe(caminho_ficha):
        arquivos.gravar_json(
            caminho_ficha,
            FichaEscolha(
                id=caso.id,
                tipo=caso.tipo,
                rotulo=caso.rotulo,
                area=caso.area,
                materia=caso.materia,
                tese=caso.tese,
                rito=caso.rito,
                polo=caso.polo,
                situacao_de_fato=caso.situacao_de_fato,
                quando_usar=redigida.quando_usar,
                quando_nao_usar=redigida.quando_nao_usar,
                fatos_a_substituir=list(redigida.fatos_a_substituir),
                pedidos=list(redigida.pedidos),
                versao_aprovada=versao,
                rodada=ctx.rodada,
            ),
        )


# ---------------------------------------------------------------------------
# Relatório
# ---------------------------------------------------------------------------


def sortear(aprovados: Sequence[str]) -> list[str]:
    """Os casos aprovados para leitura opcional, com a semente fixa 32."""
    gerador = random.Random(SEMENTE_DO_SORTEIO)
    ordenados = sorted(aprovados)
    return sorted(gerador.sample(ordenados, min(LIDOS_NO_SORTEIO, len(ordenados))))


def _linha(caso: CasoBase, desfecho: DesfechoBase | None) -> str:
    if desfecho is None:
        return f"- {caso.id}: ainda não rodado"
    if desfecho.situacao == "aprovada":
        return f"- {caso.id}: aprovada na versão {desfecho.versao}"
    motivo = (desfecho.motivo or "").strip().replace("\n", " ")
    return f"- {caso.id}: descartada ({desfecho.causa}) na versão {desfecho.versao}: {motivo}"


def _relatorio(ctx: _Contexto, casos: Sequence[CasoBase]) -> str:
    arquivos = ctx.servicos.arquivos
    desfechos = {
        c.id: arquivos.ler_json(f"{ctx.pasta}/{c.id}_desfecho.json", DesfechoBase)
        for c in casos
        if arquivos.existe(f"{ctx.pasta}/{c.id}_desfecho.json")
    }
    custo = sum(
        c.custo_milionesimos for c in ctx.servicos.registro.chamadas() if c.rodada == ctx.rodada
    )
    aprovados = [i for i, d in desfechos.items() if d.situacao == "aprovada"]
    linhas = [
        f"# Base de petições-modelo — rodada {ctx.rodada}",
        "",
        f"- Aprovadas: {len(aprovados)}; descartadas: "
        f"{sum(d.situacao == 'descartada' for d in desfechos.values())}; "
        f"ainda não rodadas: {len(casos) - len(desfechos)}.",
        f"- Custo da rodada: US$ {custo / MILIONESIMOS_POR_DOLAR:.2f} "
        f"(somado de `saida/registro/chamadas.jsonl`).",
        "",
        "## Casos",
        "",
        *(_linha(c, desfechos.get(c.id)) for c in casos),
        "",
        f"## Leitura opcional (sorteio com a semente {SEMENTE_DO_SORTEIO})",
        "",
        *(f"- {i}: `aprovadas/{i}.md`" for i in sortear(aprovados)),
        "",
    ]
    nome = "relatorio.md"
    numero = 1
    while arquivos.existe(f"{ctx.pasta}/{nome}"):
        numero += 1
        nome = f"relatorio_{numero}.md"
    caminho = f"{ctx.pasta}/{nome}"
    arquivos.gravar_texto(caminho, "\n".join(linhas))
    return caminho


# ---------------------------------------------------------------------------
# Comando
# ---------------------------------------------------------------------------


def rodar(
    rodada: str,
    escolhidos: Sequence[str] | None,
    servicos: Servicos,
    avisar: Callable[[str], None] = lambda linha: None,
) -> Execucao:
    if not RODADA.match(rodada):
        raise ErroBase(f"rodada {rodada!r}: começa com b e tem dois dígitos (b01, b02...)")
    arquivos = servicos.arquivos
    casos = ler_casos(arquivos)
    ids = [c.id for c in casos]
    if escolhidos is not None:
        desconhecidos = [i for i in escolhidos if i not in ids]
        if desconhecidos or not escolhidos:
            raise ErroBase(f"caso desconhecido: {', '.join(desconhecidos) or '(nenhum)'}")
    if servicos.api_claude is None:
        raise ErroBase("sem a chave da API (variável ANTHROPIC_API_KEY)")
    ctx = _Contexto(
        rodada=rodada,
        servicos=servicos,
        api=servicos.api_claude,
        tabela=arquivos.ler_json(TABELA, TabelaNormas),
        termos=arquivos.ler_json(TERMOS, TermosInequivocos),
        campos=ler_campos(arquivos),
        catalogo=arquivos.ler_json(CATALOGO, CatalogoTipos),
    )
    execucao = Execucao()
    for caso in casos:
        if escolhidos is not None and caso.id not in escolhidos:
            continue
        caminho = f"{ctx.pasta}/{caso.id}_desfecho.json"
        if arquivos.existe(caminho):
            execucao.desfechos[caso.id] = arquivos.ler_json(caminho, DesfechoBase)
            continue
        try:
            desfecho = _caso(caso, ctx)
        except _Parada as parada:
            execucao.parada = parada.situacao
            avisar(f"{caso.id}: parado ({parada.situacao}); rode o comando de novo para retomar")
            return execucao
        arquivos.gravar_json(caminho, desfecho)
        execucao.desfechos[caso.id] = desfecho
        avisar(_linha(caso, desfecho)[2:])
    execucao.relatorio = _relatorio(ctx, casos)
    return execucao
