"""Regras fixas que dizem se o lançamento é venda, compra de estoque ou devolução."""

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import replace

from desafio.ficha import Aviso, CampoOrganizado, Ficha
from desafio.pagamento import onde_conferir

VENDA = "Venda"
COMPRA_DE_ESTOQUE = "Compra de estoque"
DEVOLUCAO = "Devolução"
TIPOS_NA_OBSERVACAO = {
    "compra de estoque": COMPRA_DE_ESTOQUE,
    "devolveu": DEVOLUCAO,
}


def organizar_tipo(observacao: str) -> CampoOrganizado:
    """Diz o tipo do lançamento pela observação.

    Args:
        observacao: O que ela escreveu em "obs".

    Returns:
        Compra de estoque ou Devolução quando a observação diz; senão, Venda.
    """
    texto = observacao.strip().lower()
    for palavras, tipo in TIPOS_NA_OBSERVACAO.items():
        if palavras in texto:
            return CampoOrganizado(
                valor=tipo,
                aviso=Aviso(
                    tipo="escrito", motivo=f'A observação diz "{observacao.strip()}".'
                ),
            )
    return CampoOrganizado(
        valor=VENDA,
        aviso=Aviso(tipo="escrito", motivo="A observação não diz outra coisa."),
    )


def marcar_repetidas(fichas: Sequence[Ficha]) -> list[Ficha]:
    """Marca o tipo das linhas iguais em tudo como a confirmar.

    Args:
        fichas: As fichas, na ordem da planilha.

    Returns:
        As fichas, com o tipo das linhas repetidas a confirmar e o mesmo valor.
    """
    textos = {
        ficha.linha: tuple(texto.strip() for texto in ficha.original.values())
        for ficha in fichas
    }
    linhas_por_texto: defaultdict[tuple[str, ...], list[int]] = defaultdict(list)
    for linha, texto in textos.items():
        linhas_por_texto[texto].append(linha)
    marcadas = []
    for ficha in fichas:
        iguais = [
            linha
            for linha in linhas_por_texto[textos[ficha.linha]]
            if linha != ficha.linha
        ]
        if not iguais:
            marcadas.append(ficha)
            continue
        outras = " e ".join(f"linha {linha}" for linha in iguais)
        motivo = (
            f"Esta anotação é igual em tudo à da {outras}: pode ser uma venda só, "
            "anotada duas vezes, ou duas vendas iguais."
        )
        aviso = Aviso(
            tipo="a confirmar",
            motivo=motivo,
            onde_conferir=onde_conferir(ficha.como_pagou),
        )
        marcadas.append(replace(ficha, tipo=replace(ficha.tipo, aviso=aviso)))
    return marcadas
