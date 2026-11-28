from pathlib import Path

from openpyxl import Workbook

from desafio.ficha import ler_linhas

CABECALHO = ["data", "oq vendeu", "entrega ou loja"]


def criar_original(caminho: Path, linhas: list[list[str | None]]) -> None:
    """Grava uma planilha original de teste."""
    pasta = Workbook()
    aba = pasta.active
    assert aba is not None
    aba.append(CABECALHO)
    for linha in linhas:
        aba.append(linha)
    pasta.save(caminho)


def test_ler_linhas_deixa_de_fora_a_linha_vazia(tmp_path: Path) -> None:
    """A linha totalmente vazia não vira linha lida."""
    caminho = tmp_path / "original.xlsx"
    criar_original(caminho, [["04/08/2026", "anel", "loja"], [None, None, None]])

    assert [linha.linha for linha in ler_linhas(caminho)] == [2]


def test_ler_linhas_guarda_o_numero_da_linha_do_excel(tmp_path: Path) -> None:
    """Depois de uma linha vazia, o número segue o do Excel."""
    caminho = tmp_path / "original.xlsx"
    criar_original(
        caminho,
        [["04/08/2026", "anel", "loja"], [None, None, None], ["05/08", "colar", ""]],
    )

    assert [linha.linha for linha in ler_linhas(caminho)] == [2, 4]


def test_ler_linhas_guarda_o_texto_como_ela_escreveu(tmp_path: Path) -> None:
    """Um texto com espaço, como " 2", fica com o espaço."""
    caminho = tmp_path / "original.xlsx"
    criar_original(caminho, [["20/9", "kit presente", " 2"]])

    assert ler_linhas(caminho)[0].colunas["entrega ou loja"] == " 2"


def test_ler_linhas_deixa_de_fora_a_linha_so_com_espacos(tmp_path: Path) -> None:
    """Uma linha só com espaços conta como vazia."""
    caminho = tmp_path / "original.xlsx"
    criar_original(caminho, [["04/08/2026", "anel", "loja"], [" ", None, None]])

    assert [linha.linha for linha in ler_linhas(caminho)] == [2]
