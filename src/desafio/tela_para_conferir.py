"""A parte "Para conferir" da tela: as dúvidas da planilha antiga, por assunto."""

from collections.abc import Callable, Sequence

import streamlit

from desafio.planilha import LINHA_ORIGINAL, ORIGINAL, organizar
from desafio.relatorio import (
    ANO_DEDUZIDO,
    DATAS_PELAS_ANOTACOES_EM_VOLTA,
    DIA_E_MES_TROCAVEIS,
    DIA_FORA_DA_ORDEM,
    ENTREGA,
    MES_DIFERENTE,
    MES_FORA_DO_PERIODO,
    PAGAMENTO,
    PRA_QUEM,
    REPETIDAS,
    SO_SEPARADOS,
    VALORES,
    ItemParaConferir,
    Situacao,
    montar_para_conferir,
)
from desafio.vendas import NUMERO, Venda

GRUPOS = (
    (
        "🔴 Confira primeiro",
        "red",
        "Podem mudar o total ou o mês da venda.",
        (
            MES_FORA_DO_PERIODO,
            DATAS_PELAS_ANOTACOES_EM_VOLTA,
            MES_DIFERENTE,
            REPETIDAS,
            VALORES,
            DIA_FORA_DA_ORDEM,
        ),
    ),
    (
        "🟡 Confira quando puder",
        "orange",
        "Não mudam o total.",
        (PRA_QUEM, ENTREGA, PAGAMENTO),
    ),
    (
        "⚪ Só aviso",
        "gray",
        "Quase sempre estão certas; estão aqui só para você saber.",
        (ANO_DEDUZIDO, DIA_E_MES_TROCAVEIS, SO_SEPARADOS),
    ),
)
SITUACOES_DE_DATA = (
    MES_FORA_DO_PERIODO,
    DATAS_PELAS_ANOTACOES_EM_VOLTA,
    MES_DIFERENTE,
    DIA_FORA_DA_ORDEM,
    ANO_DEDUZIDO,
    DIA_E_MES_TROCAVEIS,
)

Duvidas = dict[Situacao, list[ItemParaConferir]]
VerVenda = Callable[[str], None]


@streamlit.cache_data
def carregar_duvidas() -> Duvidas:
    """Monta as dúvidas da planilha antiga uma vez só, como a aba Para conferir.

    Returns:
        Os itens de cada situação, sem gravar nada.
    """
    return montar_para_conferir(organizar(ORIGINAL))


def numeros_das_vendas(vendas: Sequence[Venda]) -> dict[str, str]:
    """Liga a linha da planilha antiga ao número da venda na tabela da tela.

    Args:
        vendas: As vendas da tabela.

    Returns:
        O número da venda de cada linha da planilha antiga; as vendas novas e
        as apagadas ficam de fora.
    """
    return {venda[LINHA_ORIGINAL]: venda[NUMERO] for venda in vendas}


def duvidas_com_venda(duvidas: Duvidas, numeros: dict[str, str]) -> Duvidas:
    """Tira as dúvidas das vendas que ela apagou da tabela.

    Args:
        duvidas: Os itens de cada situação.
        numeros: O número da venda de cada linha da planilha antiga.

    Returns:
        Os itens de cada situação cuja venda ainda está na tabela.
    """
    return {
        situacao: [item for item in itens if str(item.linha) in numeros]
        for situacao, itens in duvidas.items()
    }


def contar_duvidas(quantas: int) -> str:
    """Escreve a quantidade de dúvidas no singular ou no plural.

    Args:
        quantas: O número de dúvidas.

    Returns:
        "1 dúvida" ou "3 dúvidas", por exemplo.
    """
    return f"{quantas} dúvida" if quantas == 1 else f"{quantas} dúvidas"


def mostrar_introducao(duvidas: Duvidas) -> None:
    """Explica em poucas frases o que é esta parte e quantas dúvidas há.

    Args:
        duvidas: Os itens de cada situação.
    """
    total = sum(len(itens) for itens in duvidas.values())
    de_data = len(
        {item.linha for situacao in SITUACOES_DE_DATA for item in duvidas[situacao]}
    )
    streamlit.info(
        f"Na sua planilha antiga, encontrei **{total} coisas** que eu precisei "
        "adivinhar ou arrumar. A maioria é de **datas**: suas vendas são de "
        f"agosto e setembro, e **{de_data} vendas** tinham a data fora desses "
        "meses, fora da ordem, sem ano ou vazia.\n\n"
        "Elas estão separadas da mais importante para a menos importante."
    )
    for titulo, cor, _, situacoes in GRUPOS:
        quantas = sum(len(duvidas[situacao]) for situacao in situacoes)
        streamlit.markdown(f"**:{cor}[{titulo}: {contar_duvidas(quantas)}]**")


def mostrar_cartao(
    item: ItemParaConferir, numero: str, chave: str, ver_venda: VerVenda
) -> None:
    """Mostra uma dúvida num cartão, com o botão de ver a venda na tabela.

    Args:
        item: A dúvida.
        numero: O número da venda na tabela da tela.
        chave: O nome do botão na tela.
        ver_venda: O que fazer quando ela toca no botão, com o número da venda.
    """
    with streamlit.container(border=True):
        streamlit.markdown(f"🧾 **Venda nº {numero}** · {item.venda}")
        streamlit.markdown(f"✏️ **O que eu fiz:** {item.o_que_ficou}")
        if item.onde_conferir:
            streamlit.markdown(f"🔍 **Onde conferir:** {item.onde_conferir}")
        streamlit.button(
            "Ver esta venda na tabela",
            width="stretch",
            on_click=ver_venda,
            args=(numero,),
            key=chave,
        )


def mostrar_para_conferir(vendas: Sequence[Venda], ver_venda: VerVenda) -> None:
    """Mostra a introdução e os três grupos, com uma caixa por assunto.

    Args:
        vendas: As vendas da tabela.
        ver_venda: O que fazer quando ela toca em "Ver esta venda na tabela".
    """
    numeros = numeros_das_vendas(vendas)
    duvidas = duvidas_com_venda(carregar_duvidas(), numeros)
    mostrar_introducao(duvidas)
    for titulo, cor, frase, situacoes in GRUPOS:
        quantas = sum(len(duvidas[situacao]) for situacao in situacoes)
        streamlit.subheader(f":{cor}[{titulo}]")
        streamlit.caption(f"{contar_duvidas(quantas)}. {frase}")
        for situacao in situacoes:
            itens = duvidas[situacao]
            if not itens:
                continue
            titulo_da_caixa = f"{situacao.titulo} ({contar_duvidas(len(itens))})"
            with streamlit.expander(titulo_da_caixa):
                streamlit.caption(situacao.explicacao)
                for posicao, item in enumerate(itens):
                    mostrar_cartao(
                        item,
                        numeros[str(item.linha)],
                        f"ver_{situacao.titulo}_{posicao}",
                        ver_venda,
                    )
