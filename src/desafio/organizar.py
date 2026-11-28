"""Monta a ficha de cada lançamento, com todos os campos pelas regras."""

from collections.abc import Mapping, Sequence

from desafio.cliente import organizar_pra_quem, rastreio_em_pra_quem
from desafio.entrega import organizar_entrega
from desafio.ficha import (
    COLUNA_DA_ENTREGA,
    COLUNA_DA_OBSERVACAO,
    COLUNA_DAS_VEZES,
    COLUNA_DE_COMO_PAGOU,
    COLUNA_DE_PRA_QUEM,
    COLUNA_DO_CARTAO,
    COLUNA_DO_PRODUTO,
    COLUNA_DO_RASTREIO,
    COLUNA_DO_VALOR,
    DataOrganizada,
    Ficha,
    LinhaOriginal,
    campo_como_escrito,
)
from desafio.pagamento import onde_conferir, organizar_pagamento
from desafio.produto import organizar_produto
from desafio.tipo import marcar_repetidas, organizar_tipo
from desafio.valor import conferir_valores, organizar_valor


def montar_ficha(linha: LinhaOriginal, data: DataOrganizada) -> Ficha:
    """Monta a ficha de uma linha, com a data já organizada.

    Args:
        linha: A linha original.
        data: A data organizada da linha.

    Returns:
        A ficha, com cada campo organizado e o seu aviso.
    """
    colunas = linha.colunas
    observacao = colunas.get(COLUNA_DA_OBSERVACAO, "")
    pra_quem = colunas.get(COLUNA_DE_PRA_QUEM, "")
    pagamento = organizar_pagamento(
        colunas.get(COLUNA_DE_COMO_PAGOU, ""),
        colunas.get(COLUNA_DO_CARTAO, ""),
        colunas.get(COLUNA_DAS_VEZES, ""),
        observacao,
    )
    onde_conferir_da_venda = onde_conferir(pagamento.como_pagou)
    valor = organizar_valor(colunas.get(COLUNA_DO_VALOR, ""), onde_conferir_da_venda)
    entrega = organizar_entrega(
        colunas.get(COLUNA_DA_ENTREGA, ""),
        colunas.get(COLUNA_DO_RASTREIO, ""),
        onde_conferir_da_venda,
    )
    return Ficha(
        linha=linha.linha,
        original=dict(colunas),
        data=data,
        tipo=organizar_tipo(observacao),
        produto=organizar_produto(colunas.get(COLUNA_DO_PRODUTO, "")),
        pra_quem=organizar_pra_quem(pra_quem, observacao, onde_conferir_da_venda),
        valor=valor.valor,
        frete=valor.frete,
        como_pagou=pagamento.como_pagou,
        bandeira_do_cartao=pagamento.bandeira_do_cartao,
        vezes=pagamento.vezes,
        entrega_ou_loja=entrega.entrega_ou_loja,
        como_entregou=entrega.como_entregou,
        rastreio=rastreio_em_pra_quem(pra_quem, onde_conferir_da_venda)
        or entrega.rastreio,
        observacao=campo_como_escrito(observacao),
    )


def montar_fichas(
    linhas: Sequence[LinhaOriginal], datas: Mapping[int, DataOrganizada]
) -> list[Ficha]:
    """Monta uma ficha por linha e compara as fichas entre si.

    Args:
        linhas: As linhas originais.
        datas: A data organizada de cada linha, pelo número da linha.

    Returns:
        As fichas, na ordem da planilha, com as linhas repetidas e os valores
        conferidos.
    """
    fichas = [montar_ficha(linha, datas[linha.linha]) for linha in linhas]
    return conferir_valores(marcar_repetidas(fichas))
