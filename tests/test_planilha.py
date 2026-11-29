from dataclasses import replace
from pathlib import Path

from openpyxl import Workbook, load_workbook

from desafio.ficha import Aviso, DataOrganizada, Ficha, LinhaOriginal
from desafio.organizar import montar_ficha
from desafio.planilha import (
    COLUNAS_DAS_VENDAS,
    ORIGINAL,
    chave_da_data,
    gravar,
    linha_das_vendas,
    organizar,
)
from desafio.relatorio import montar_para_conferir

DATA_ESCRITA = DataOrganizada(
    valor="11/08/2026", aviso=Aviso(tipo="escrito", motivo="Escrita.")
)
DATA_DEDUZIDA = DataOrganizada(
    valor="11/08/2026", aviso=Aviso(tipo="deduzido", motivo="Estava sem data.")
)
BOLSA = {"oq vendeu": "bolsa pequena", "valor": "120", "como pagou": "pix"}


def ficha(data: DataOrganizada) -> Ficha:
    """Monta a ficha da linha 14 com a data dada."""
    return montar_ficha(LinhaOriginal(14, BOLSA), data)


def test_organizar_le_a_data_e_monta_a_ficha(tmp_path: Path) -> None:
    """A planilha original vira uma ficha por anotação, com a data organizada."""
    caminho = tmp_path / "original.xlsx"
    pasta = Workbook()
    aba = pasta.worksheets[0]
    aba.append(["data", "oq vendeu"])
    aba.append(["2026-08-06", "anel"])
    pasta.save(caminho)

    assert [ficha.data.valor for ficha in organizar(caminho)] == ["06/08/2026"]


def test_linha_das_vendas_marca_a_data_deduzida_como_duvidosa() -> None:
    """A data deduzida sai com "sim" na coluna Data duvidosa."""
    assert linha_das_vendas(ficha(DATA_DEDUZIDA))[1] == "sim"


def test_linha_das_vendas_tem_uma_celula_por_coluna() -> None:
    """A linha da aba Vendas tem um valor para cada coluna."""
    linha = linha_das_vendas(ficha(DATA_ESCRITA))

    assert len(linha) == len(COLUNAS_DAS_VENDAS)


def test_linha_das_vendas_termina_com_a_linha_original() -> None:
    """A última coluna é o número da linha na planilha original."""
    assert linha_das_vendas(ficha(DATA_ESCRITA))[-1] == 14


def test_gravar_cria_as_abas_de_leitura_vendas_e_duvidas(tmp_path: Path) -> None:
    """A planilha organizada tem a aba de leitura, as duas de vendas e a de dúvidas."""
    caminho = tmp_path / "organizada.xlsx"

    gravar([ficha(DATA_ESCRITA)], caminho)

    assert load_workbook(caminho).sheetnames == [
        "Leia primeiro",
        "Vendas por data",
        "Vendas na ordem dela",
        "Para conferir",
    ]


def test_gravar_escreve_o_cabecalho_das_vendas(tmp_path: Path) -> None:
    """A primeira linha da aba Vendas por data traz as colunas da tela."""
    caminho = tmp_path / "organizada.xlsx"

    gravar([ficha(DATA_ESCRITA)], caminho)

    aba = load_workbook(caminho)["Vendas por data"]
    assert next(aba.iter_rows(values_only=True)) == COLUNAS_DAS_VENDAS


def test_gravar_escreve_o_titulo_da_situacao_com_duvida(tmp_path: Path) -> None:
    """A aba Para conferir traz o título da situação que tem dúvida."""
    caminho = tmp_path / "organizada.xlsx"

    gravar([ficha(DATA_DEDUZIDA)], caminho)

    textos = [linha[0] for linha in load_workbook(caminho)["Para conferir"].values]
    assert "Datas deduzidas pelas anotações de cima e de baixo" in textos


def test_chave_da_data_poe_o_dia_antes_do_mes_seguinte() -> None:
    """A venda de 31/08 vem antes da de 02/09, mesmo numa linha de baixo."""
    trinta_e_um = replace(DATA_ESCRITA, valor="31/08/2026")
    dois = replace(DATA_ESCRITA, valor="02/09/2026")

    assert chave_da_data(ficha(trinta_e_um)) < chave_da_data(ficha(dois))


def test_chave_da_data_poe_a_data_vazia_no_fim() -> None:
    """A anotação sem data fica depois de todas as datadas."""
    vazia = replace(DATA_ESCRITA, valor="")

    assert chave_da_data(ficha(DATA_ESCRITA)) < chave_da_data(ficha(vazia))


def test_nenhuma_frase_da_planilha_real_termina_com_pergunta() -> None:
    """Na planilha real, nenhuma frase de Para conferir pergunta à Maria."""
    partes = montar_para_conferir(organizar(ORIGINAL))

    assert not [
        item
        for itens in partes.values()
        for item in itens
        if item.o_que_ficou.endswith("?")
    ]
