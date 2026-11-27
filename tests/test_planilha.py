from pathlib import Path

from openpyxl import Workbook, load_workbook

from desafio.planilha import (
    Lancamento,
    descobrir_ano,
    gravar,
    ler_lancamentos,
    organizar,
)

CABECALHO = ["data", "oq vendeu", "valor"]


def lancamento(linha: int, data: str, valor: str = "25") -> Lancamento:
    """Monta um lançamento com as colunas de teste."""
    return Lancamento(linha, {"data": data, "oq vendeu": "anel", "valor": valor})


def criar_original(caminho: Path, linhas: list[list[str | None]]) -> None:
    """Grava uma planilha original de teste."""
    pasta = Workbook()
    aba = pasta.active
    assert aba is not None
    aba.append(CABECALHO)
    for linha in linhas:
        aba.append(linha)
    pasta.save(caminho)


def test_ler_lancamentos_ignora_linha_vazia(tmp_path: Path) -> None:
    """A linha totalmente vazia não vira lançamento."""
    caminho = tmp_path / "original.xlsx"
    criar_original(caminho, [["04/08/2026", "anel", "25"], [None, None, None]])

    _, lancamentos = ler_lancamentos(caminho)

    assert [item.linha for item in lancamentos] == [2]


def test_descobrir_ano_pela_primeira_e_ultima_data() -> None:
    """A primeira e a última data com ano de 2026 dão o ano 2026."""
    lancamentos = [lancamento(2, "04/08/2026"), lancamento(3, "4/8")]
    lancamentos.append(lancamento(4, "2026-09-05"))

    assert descobrir_ano(lancamentos) == 2026


def test_descobrir_ano_com_anos_diferentes_e_none() -> None:
    """Se a primeira e a última data têm anos diferentes, o ano fica sem saber."""
    lancamentos = [lancamento(2, "04/08/2025"), lancamento(3, "05/09/2026")]

    assert descobrir_ano(lancamentos) is None


def test_organizar_grava_data_e_valor_organizados() -> None:
    """A venda organizada traz a data e o valor no formato brasileiro."""
    resultado = organizar(CABECALHO, [lancamento(2, "2026-08-06", "R$ 35")])

    assert resultado.vendas == [["2", "06/08/2026", "anel", "35,00"]]


def test_organizar_mantem_o_texto_que_falta() -> None:
    """Uma data que falta fica como a dona escreveu."""
    resultado = organizar(CABECALHO, [lancamento(2, "ontem")])

    assert resultado.vendas[0][1] == "ontem"


def test_linha_escrita_nao_vai_para_conferir() -> None:
    """Uma linha com data e valor escritos não gera dúvida."""
    resultado = organizar(CABECALHO, [lancamento(2, "04/08/2026")])

    assert resultado.para_conferir == []


def test_data_deduzida_vai_para_conferir() -> None:
    """Uma data deduzida vira uma dúvida com o número da linha."""
    resultado = organizar(CABECALHO, [lancamento(2, "8/16/26")])

    assert [numero for numero, _ in resultado.para_conferir] == [2]


def test_linha_repetida_vai_para_conferir() -> None:
    """Uma linha igual a outra vira uma dúvida que cita a primeira."""
    resultado = organizar(
        CABECALHO, [lancamento(2, "04/08/2026"), lancamento(3, "04/08/2026")]
    )

    assert (
        resultado.para_conferir[0][0] == 3
        and "linha 2" in (resultado.para_conferir[0][1])
    )


def test_gravar_cria_as_duas_abas(tmp_path: Path) -> None:
    """A planilha organizada tem as abas "Vendas" e "Para conferir"."""
    caminho = tmp_path / "organizada.xlsx"

    gravar(organizar(CABECALHO, [lancamento(2, "4/8")]), caminho)

    assert load_workbook(caminho).sheetnames == ["Vendas", "Para conferir"]
