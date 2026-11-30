"""Organiza a planilha original da Maria e grava a planilha organizada."""

from collections.abc import Sequence
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

from desafio.datas import organizar_datas
from desafio.ficha import COLUNA_DA_DATA, Ficha, ler_linhas
from desafio.organizar import montar_fichas
from desafio.relatorio import (
    PERGUNTA_DAS_DATAS,
    montar_leia_primeiro,
    montar_para_conferir,
)

DADOS = Path(__file__).resolve().parents[2] / "dados"
ORIGINAL = DADOS / "planilha_original_maria.xlsx"
ORGANIZADA = DADOS / "planilha_organizada.xlsx"
DATA_DUVIDOSA = "Data duvidosa"
LINHA_ORIGINAL = "Linha original"
SIM, NAO = "sim", "não"
COLUNAS_DAS_VENDAS = (
    "Data",
    DATA_DUVIDOSA,
    "Tipo",
    "Produto",
    "Quantidade",
    "Pra quem",
    "Valor",
    "Frete",
    "Como pagou",
    "Bandeira do cartão",
    "Vezes",
    "Entrega ou loja",
    "Como entregou",
    "Rastreio",
    "Observação",
    LINHA_ORIGINAL,
)
COLUNAS_DE_PARA_CONFERIR = ("Linha original", "Venda", "O que ficou", "Onde conferir")
VENDAS_POR_DATA = "Vendas por data"
VENDAS_NA_ORDEM_DELA = "Vendas na ordem dela"


def organizar(caminho: Path) -> list[Ficha]:
    """Lê a planilha original e monta a ficha de cada anotação.

    Args:
        caminho: O arquivo .xlsx original, que nunca é alterado.

    Returns:
        As fichas, na ordem da planilha.
    """
    linhas = ler_linhas(caminho)
    datas = organizar_datas(
        {linha.linha: linha.colunas.get(COLUNA_DA_DATA, "") for linha in linhas}
    )
    return montar_fichas(linhas, datas)


def linha_das_vendas(ficha: Ficha) -> list[str | int]:
    """Monta a linha de uma ficha na aba "Vendas".

    Args:
        ficha: A ficha da anotação.

    Returns:
        Os valores na ordem de COLUNAS_DAS_VENDAS.
    """
    return [
        ficha.data.valor,
        SIM if ficha.data.duvidosa else NAO,
        ficha.tipo.valor,
        ficha.produto.valor,
        "",
        ficha.pra_quem.valor,
        ficha.valor.valor,
        ficha.frete.valor,
        ficha.como_pagou.valor,
        ficha.bandeira_do_cartao.valor,
        ficha.vezes.valor,
        ficha.entrega_ou_loja.valor,
        ficha.como_entregou.valor,
        ficha.rastreio.valor,
        ficha.observacao.valor,
        ficha.linha,
    ]


def chave_da_data(ficha: Ficha) -> tuple[bool, str, int]:
    """Monta a chave que ordena as fichas pela data e, no mesmo dia, pela linha.

    Args:
        ficha: A ficha da anotação.

    Returns:
        A chave: as datas vazias por último, a data como AAAAMMDD e a linha.
    """
    ano_mes_dia = "".join(reversed(ficha.data.valor.split("/")))
    return not ficha.data.valor, ano_mes_dia, ficha.linha


def gravar_vendas(pasta: Workbook, titulo: str, fichas: Sequence[Ficha]) -> None:
    """Grava uma aba de vendas, com o cabeçalho e uma linha por ficha.

    Args:
        pasta: A planilha que está sendo montada.
        titulo: O nome da aba.
        fichas: As fichas, na ordem em que entram na aba.
    """
    aba = pasta.create_sheet(titulo)
    aba.append(COLUNAS_DAS_VENDAS)
    for ficha in fichas:
        aba.append(linha_das_vendas(ficha))


def gravar_para_conferir(pasta: Workbook, fichas: Sequence[Ficha]) -> None:
    """Grava a aba "Para conferir", com uma tabela por situação.

    Args:
        pasta: A planilha que está sendo montada.
        fichas: As fichas, na ordem da planilha.
    """
    aba = pasta.create_sheet("Para conferir")
    for letra, largura in zip("ABCD", (16, 50, 90, 45)):
        aba.column_dimensions[letra].width = largura
    for situacao, itens in montar_para_conferir(fichas).items():
        if not itens:
            continue
        aba.append([situacao.titulo])
        aba.cell(row=aba.max_row, column=1).font = Font(bold=True, size=13)
        aba.append([situacao.explicacao])
        aba.append(COLUNAS_DE_PARA_CONFERIR)
        for coluna in range(1, len(COLUNAS_DE_PARA_CONFERIR) + 1):
            aba.cell(row=aba.max_row, column=coluna).font = Font(bold=True)
        for item in itens:
            aba.append([item.linha, item.venda, item.o_que_ficou, item.onde_conferir])
        aba.append([])


def gravar(fichas: Sequence[Ficha], caminho: Path) -> None:
    """Grava a planilha com as abas de leitura, de vendas e "Para conferir".

    Args:
        fichas: As fichas, na ordem da planilha.
        caminho: O arquivo .xlsx que será criado.
    """
    pasta = Workbook()
    leia_primeiro = pasta.worksheets[0]
    leia_primeiro.title = "Leia primeiro"
    leia_primeiro.column_dimensions["A"].width = 100
    for frase in montar_leia_primeiro(fichas):
        leia_primeiro.append([frase])
        if frase == PERGUNTA_DAS_DATAS:
            leia_primeiro.cell(leia_primeiro.max_row, 1).font = Font(bold=True)
    gravar_vendas(pasta, VENDAS_POR_DATA, sorted(fichas, key=chave_da_data))
    gravar_vendas(pasta, VENDAS_NA_ORDEM_DELA, fichas)
    gravar_para_conferir(pasta, fichas)
    pasta.save(caminho)


def main() -> None:
    """Organiza a planilha real da Maria e mostra quantas dúvidas há em cada parte."""
    fichas = organizar(ORIGINAL)
    gravar(fichas, ORGANIZADA)
    print(f"Gravada {ORGANIZADA}, com {len(fichas)} anotações.")
    for situacao, itens in montar_para_conferir(fichas).items():
        print(f"{situacao.titulo}: {len(itens)}")


if __name__ == "__main__":
    main()
