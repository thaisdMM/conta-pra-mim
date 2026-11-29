"""Regras fixas que organizam o valor e o frete de cada lançamento."""

import re
from collections import Counter, defaultdict
from collections.abc import Sequence
from dataclasses import dataclass, replace
from decimal import Decimal

from desafio.ficha import Aviso, CampoOrganizado, Ficha
from desafio.pagamento import onde_conferir
from desafio.tipo import VENDA

VALOR = re.compile(r"(?:R\$)?\s*(-?\d+)(?:,(\d{2}))?")
VALOR_COM_FRETE = re.compile(r"(.+?)\s*\+\s*(.+?)\s*frete")
SEM_FRETE = CampoOrganizado(
    valor="", aviso=Aviso(tipo="escrito", motivo="Ela não escreveu frete.")
)


@dataclass(frozen=True)
class ValorEFrete:
    """O valor da venda e o frete, em campos separados.

    Attributes:
        valor: O valor da venda, sem o frete.
        frete: O valor da entrega.
    """

    valor: CampoOrganizado
    frete: CampoOrganizado


def ler_reais(texto: str) -> Decimal | None:
    """Lê um valor em reais, como "R$ 35", "28,00" ou "-40".

    Args:
        texto: O valor como ela escreveu.

    Returns:
        O valor, ou None se o texto não é um valor.
    """
    achado = VALOR.fullmatch(texto.strip())
    if achado is None:
        return None
    return Decimal(f"{achado[1]}.{achado[2] or '00'}")


def formatar_reais(valor: Decimal) -> str:
    """Escreve o valor com vírgula e duas casas.

    Args:
        valor: O valor.

    Returns:
        O valor em texto, como 35,00.
    """
    return f"{valor:.2f}".replace(".", ",")


def escrever_reais_na_tela(valor: Decimal) -> str:
    """Escreve o valor para a Maria ler, com o ponto do milhar.

    Args:
        valor: O valor.

    Returns:
        O valor em texto, como R$ 1.234,56.
    """
    com_milhar = f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {com_milhar}"


def separar_frete(texto: str) -> ValorEFrete | None:
    """Separa o valor da venda e o frete escritos juntos, como "35+12 frete".

    Args:
        texto: O valor como ela escreveu.

    Returns:
        O valor e o frete, separados, ou None se o texto não traz frete.
    """
    achado = VALOR_COM_FRETE.fullmatch(texto.strip())
    if achado is None:
        return None
    venda, frete = ler_reais(achado[1]), ler_reais(achado[2])
    if venda is None or frete is None:
        return None
    motivo = (
        f'Ela escreveu "{texto.strip()}": R$ {formatar_reais(venda)} da venda, '
        f"mais R$ {formatar_reais(frete)} de frete, total R$ "
        f"{formatar_reais(venda + frete)}."
    )
    aviso = Aviso(tipo="separado", motivo=motivo)
    return ValorEFrete(
        valor=CampoOrganizado(valor=formatar_reais(venda), aviso=aviso),
        frete=CampoOrganizado(valor=formatar_reais(frete), aviso=aviso),
    )


def organizar_valor(texto: str, onde_conferir: str) -> ValorEFrete:
    """Organiza o valor e o frete de um lançamento.

    Args:
        texto: O valor como ela escreveu.
        onde_conferir: Onde a Maria confere, pela forma de pagamento.

    Returns:
        O valor e o frete; o valor fica vazio e a confirmar quando está vazio
        ou não dá para ler.
    """
    separado = separar_frete(texto)
    if separado is not None:
        return separado
    valor = ler_reais(texto)
    if valor is not None:
        motivo = f'Estava escrito "{texto.strip()}"; só mudou o formato.'
        return ValorEFrete(
            valor=CampoOrganizado(
                valor=formatar_reais(valor),
                aviso=Aviso(tipo="escrito", motivo=motivo),
            ),
            frete=SEM_FRETE,
        )
    motivo = (
        "Estava sem valor."
        if not texto.strip()
        else f'Não deu para ler o valor "{texto.strip()}".'
    )
    return ValorEFrete(
        valor=CampoOrganizado(
            valor="",
            aviso=Aviso(tipo="a confirmar", motivo=motivo, onde_conferir=onde_conferir),
        ),
        frete=SEM_FRETE,
    )


def valores_das_vendas_por_produto(fichas: Sequence[Ficha]) -> dict[str, list[str]]:
    """Junta os valores das vendas com valor, pelo produto organizado.

    Args:
        fichas: As fichas.

    Returns:
        Os valores de cada produto, na ordem da planilha.
    """
    valores: defaultdict[str, list[str]] = defaultdict(list)
    for ficha in fichas:
        if ficha.tipo.valor == VENDA and ficha.valor.valor:
            valores[ficha.produto.valor].append(ficha.valor.valor)
    return valores


def deduzir_valor_vazio(ficha: Ficha, valores_do_produto: Sequence[str]) -> Ficha:
    """Deduz o valor de uma venda sem valor pelas outras vendas do mesmo produto.

    Args:
        ficha: A ficha da venda sem valor.
        valores_do_produto: Os valores das outras vendas do mesmo produto.

    Returns:
        A ficha com o valor deduzido quando todas as outras vendas têm o mesmo
        valor; senão, com o valor a confirmar e os valores diferentes no motivo.
    """
    produto = ficha.produto.valor
    diferentes = list(dict.fromkeys(valores_do_produto))
    if len(diferentes) == 1:
        motivo = (
            f"Estava sem valor. Ficou R$ {diferentes[0]}, o valor de todas as "
            f"outras vendas de {produto}."
        )
        aviso = replace(ficha.valor.aviso, tipo="deduzido", motivo=motivo)
        return replace(ficha, valor=CampoOrganizado(valor=diferentes[0], aviso=aviso))
    em_texto = " e ".join(f"R$ {valor}" for valor in diferentes)
    motivo = (
        f"{ficha.valor.aviso.motivo} As outras vendas de {produto} têm valores "
        f"diferentes: {em_texto}."
    )
    aviso = replace(ficha.valor.aviso, motivo=motivo)
    return replace(ficha, valor=replace(ficha.valor, aviso=aviso))


def marcar_preco_diferente(ficha: Ficha, valores_do_produto: Sequence[str]) -> Ficha:
    """Marca o valor que difere do preço mais comum do mesmo produto.

    Args:
        ficha: A ficha da venda com valor.
        valores_do_produto: Todos os valores das vendas do mesmo produto, com o dela.

    Returns:
        A ficha com o valor a confirmar, ou igual quando o valor é o mais comum.
    """
    comum, quantas_vendas = Counter(valores_do_produto).most_common(1)[0]
    if ficha.valor.valor == comum:
        return ficha
    motivo = (
        f"Nas outras vendas, {ficha.produto.valor} custa R$ {comum} ({quantas_vendas} "
        f"vendas); nesta, R$ {ficha.valor.valor}. Pode ser outro modelo ou um "
        "erro ao escrever."
    )
    aviso = Aviso(
        tipo="a confirmar", motivo=motivo, onde_conferir=onde_conferir(ficha.como_pagou)
    )
    return replace(ficha, valor=replace(ficha.valor, aviso=aviso))


def conferir_valores(fichas: Sequence[Ficha]) -> list[Ficha]:
    """Compara o valor de cada venda com as outras vendas do mesmo produto.

    Args:
        fichas: As fichas.

    Returns:
        As fichas, com o valor deduzido nas vendas sem valor e o preço
        diferente a confirmar.
    """
    valores = valores_das_vendas_por_produto(fichas)
    conferidas = []
    for ficha in fichas:
        valores_do_produto = valores.get(ficha.produto.valor, [])
        if ficha.tipo.valor != VENDA or not valores_do_produto:
            conferidas.append(ficha)
        elif not ficha.valor.valor:
            conferidas.append(deduzir_valor_vazio(ficha, valores_do_produto))
        else:
            conferidas.append(marcar_preco_diferente(ficha, valores_do_produto))
    return conferidas
